<script lang="ts">
  import { onMount } from 'svelte';
  import { theme } from '$lib/stores/theme';

  let canvasEl = $state<HTMLCanvasElement | null>(null);
  let isLight = $derived($theme === 'light');
  let lightFloat = 0.0;
  let triggerLightRedraw: (() => void) | null = null;

  $effect(() => {
    lightFloat = isLight ? 1.0 : 0.0;
    triggerLightRedraw?.();
  });

  const VERT_SRC = `
    attribute vec2 a_pos;
    varying vec2 v_uv;
    void main() {
      v_uv = a_pos * 0.5 + 0.5;
      gl_Position = vec4(a_pos, 0.0, 1.0);
    }
  `;

  // Shared 16-bit fixed-point packing across RG/BA channels so Verlet heightfield
  // runs smoothly on 100% of WebGL1/2 devices without float texture extensions.
  const PACK_UTILS = `
    vec2 pack16(float v) {
      float u = clamp(v * 0.5 + 0.5, 0.0, 255.99 / 256.0) * 256.0;
      float hi = floor(u);
      float lo = floor(fract(u) * 256.0 + 0.5);
      if (lo >= 256.0) {
        hi = min(hi + 1.0, 255.0);
        lo = 0.0;
      }
      return vec2(hi, lo) / 255.0;
    }

    float unpack16(vec2 rg) {
      float hi = floor(rg.x * 255.0 + 0.5);
      float lo = floor(rg.y * 255.0 + 0.5);
      float u = (hi + lo / 256.0) / 256.0;
      return u * 2.0 - 1.0;
    }
  `;

  const SIM_FRAG_SRC = `
    #ifdef GL_FRAGMENT_PRECISION_HIGH
      precision highp float;
    #else
      precision mediump float;
    #endif

    varying vec2 v_uv;
    uniform sampler2D u_state;
    uniform vec2 u_texel;
    uniform vec2 u_aspect;
    uniform vec2 u_mouse;
    uniform vec2 u_prevMouse;
    uniform float u_speed;
    uniform float u_drop;

    ${PACK_UTILS}

    float segDist(vec2 p, vec2 a, vec2 b) {
      vec2 ab = b - a;
      float lenSq = dot(ab, ab);
      if (lenSq < 1e-6) return length(p - a);
      float t = clamp(dot(p - a, ab) / lenSq, 0.0, 1.0);
      return length(p - (a + ab * t));
    }

    void main() {
      vec4 here = texture2D(u_state, v_uv);
      float curr = unpack16(here.rg);
      float prev = unpack16(here.ba);

      float n = unpack16(texture2D(u_state, v_uv + vec2(0.0, u_texel.y)).rg);
      float s = unpack16(texture2D(u_state, v_uv - vec2(0.0, u_texel.y)).rg);
      float e = unpack16(texture2D(u_state, v_uv + vec2(u_texel.x, 0.0)).rg);
      float w = unpack16(texture2D(u_state, v_uv - vec2(u_texel.x, 0.0)).rg);

      float avg = (n + s + e + w) * 0.25;
      float next = (2.0 * curr - prev) + 1.72 * (avg - curr);

      // Soft boundary sponge so waves dissipate smoothly at viewport edges
      vec2 edge = smoothstep(vec2(0.0), vec2(0.05), v_uv) * smoothstep(vec2(1.0), vec2(0.95), v_uv);
      next *= mix(0.91, 0.986, edge.x * edge.y);

      // Aspect-corrected pointer/touch wake along continuous stroke segment
      vec2 p = v_uv * u_aspect;
      vec2 m1 = u_mouse * u_aspect;
      vec2 m0 = u_prevMouse * u_aspect;

      float dMove = segDist(p, m0, m1);
      float wake = exp(-dMove * dMove * 220.0) * clamp(u_speed, 0.0, 1.0);
      next -= wake * 0.16;

      if (u_drop > 0.001) {
        float dClick = length(p - m1);
        float impulse = exp(-dClick * dClick * 110.0) * u_drop;
        next -= impulse * 0.42;
      }

      next = clamp(next, -0.95, 0.95);
      gl_FragColor = vec4(pack16(next), pack16(curr));
    }
  `;

  const DISPLAY_FRAG_SRC = `
    #ifdef GL_FRAGMENT_PRECISION_HIGH
      precision highp float;
    #else
      precision mediump float;
    #endif

    varying vec2 v_uv;
    uniform sampler2D u_wave;
    uniform vec2 u_waveSize;
    uniform vec2 u_res;
    uniform float u_time;
    uniform vec2 u_mouse;
    uniform float u_hover;
    uniform float u_scroll;
    uniform float u_light;

    ${PACK_UTILS}

    // Manual 4-tap bilinear interpolation over 16-bit packed wave field
    float sampleWave(vec2 uv) {
      vec2 pos = uv * u_waveSize - 0.5;
      vec2 f = fract(pos);
      vec2 base = (floor(pos) + 0.5) / u_waveSize;
      vec2 dx = vec2(1.0 / u_waveSize.x, 0.0);
      vec2 dy = vec2(0.0, 1.0 / u_waveSize.y);

      float h00 = unpack16(texture2D(u_wave, clamp(base, 0.0, 1.0)).rg);
      float h10 = unpack16(texture2D(u_wave, clamp(base + dx, 0.0, 1.0)).rg);
      float h01 = unpack16(texture2D(u_wave, clamp(base + dy, 0.0, 1.0)).rg);
      float h11 = unpack16(texture2D(u_wave, clamp(base + dx + dy, 0.0, 1.0)).rg);

      vec2 s = f * f * (3.0 - 2.0 * f);
      return mix(mix(h00, h10, s.x), mix(h01, h11, s.x), s.y);
    }

    // Smooth 2D value noise for wide low-frequency architectural silk folds
    float hash12(vec2 p) {
      vec3 p3 = fract(vec3(p.xyx) * 0.1031);
      p3 += dot(p3, p3.yzx + 33.33);
      return fract((p3.x + p3.y) * p3.z);
    }

    float vnoise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      vec2 u = f * f * (3.0 - 2.0 * f);
      return mix(
        mix(hash12(i), hash12(i + vec2(1.0, 0.0)), u.x),
        mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), u.x),
        u.y
      );
    }

    float silkField(vec2 st, float t) {
      vec2 warp = vec2(
        vnoise(st * 1.15 + vec2(t * 0.032, -t * 0.021)),
        vnoise(st * 1.15 + vec2(-t * 0.024, t * 0.028) + 7.4)
      );
      vec2 q = st * 1.4 + warp * 0.65 + vec2(t * 0.018, -t * 0.014);
      float a = vnoise(q);
      float b = vnoise(q * 1.95 + vec2(3.1, -1.7));
      return a * 0.68 + b * 0.32;
    }

    float heightAt(vec2 uv, vec2 st, float t) {
      float silk = silkField(st, t) * 0.24;
      float wave = sampleWave(uv) * 0.72;
      return silk + wave;
    }

    void main() {
      float minDim = max(min(u_res.x, u_res.y), 1.0);
      vec2 st = (gl_FragCoord.xy - 0.5 * u_res) / minDim;
      st.y -= u_scroll * 0.14;

      float eps = 0.0045;
      vec2 uvEps = eps * (minDim / u_res);

      float hC = heightAt(v_uv, st, u_time);
      float hX = heightAt(v_uv + vec2(uvEps.x, 0.0), st + vec2(eps, 0.0), u_time);
      float hY = heightAt(v_uv + vec2(0.0, uvEps.y), st + vec2(0.0, eps), u_time);

      vec3 normal = normalize(vec3((hC - hX) * 6.5, (hC - hY) * 6.5, 0.22));
      float waveOnly = sampleWave(v_uv);
      float waveSlope = clamp(length(normal.xy) * 1.45, 0.0, 1.0);

      // Primary grazing studio key light + subtle pointer rim light
      vec3 keyDir = normalize(vec3(-0.38, 0.55, 0.74));
      float diffuse = clamp(dot(normal, keyDir), 0.0, 1.0);

      vec2 mouseUv = u_mouse / max(u_res, vec2(1.0));
      vec2 aspect = u_res / minDim;
      vec3 toMouse = vec3((mouseUv - v_uv) * aspect, 0.42);
      vec3 mouseDir = normalize(toMouse);
      vec3 viewDir = vec3(0.0, 0.0, 1.0);
      vec3 halfVec = normalize(mouseDir + viewDir);
      float mouseDist = length((v_uv - mouseUv) * aspect);

      float specKey = pow(max(dot(normal, normalize(keyDir + viewDir)), 0.0), 22.0);
      float specMouse = pow(max(dot(normal, halfVec), 0.0), 34.0) * exp(-mouseDist * mouseDist * 3.8) * u_hover;
      float poolLight = exp(-mouseDist * mouseDist * 2.4) * u_hover;

      // Keep center typography stage calm and high-contrast
      float quietStage = mix(0.65, 1.0, smoothstep(0.12, 0.72, abs(v_uv.x - 0.5) * 2.0));

      // Obsidian dark palette
      vec3 darkDeep = vec3(0.012, 0.016, 0.021);     // #030405
      vec3 darkSwell = vec3(0.043, 0.059, 0.082);    // subtle slate sheen
      vec3 darkSpec = vec3(0.72, 0.80, 0.90);
      vec3 darkAccent = vec3(1.0, 0.267, 0.0);       // #ff4400

      // Warm ceramic plaster light palette
      vec3 lightDeep = vec3(0.980, 0.976, 0.968);    // #fcfbf9
      vec3 lightSwell = vec3(0.918, 0.906, 0.886);
      vec3 lightSpec = vec3(1.0, 1.0, 1.0);
      vec3 lightAccent = vec3(0.851, 0.255, 0.0);    // #d94100

      float swellMix = smoothstep(0.04, 0.23, silkField(st, u_time) * 0.24) * quietStage;
      vec3 darkCol = mix(darkDeep, darkSwell, swellMix * 0.85 + diffuse * 0.18);
      darkCol += darkSpec * (specKey * 0.055 * quietStage + specMouse * 0.26);
      darkCol += darkSwell * poolLight * 0.45;
      darkCol += darkAccent * (abs(waveOnly) * 0.28 + waveSlope * 0.16) * clamp(poolLight * 0.85 + abs(waveOnly) * 1.4, 0.0, 0.55);

      vec3 lightCol = mix(lightDeep, lightSwell, swellMix * 0.72 + (1.0 - diffuse) * 0.16);
      lightCol += lightSpec * (specKey * 0.24 * quietStage + specMouse * 0.35);
      lightCol -= vec3(0.025, 0.028, 0.032) * waveSlope * clamp(abs(waveOnly) * 1.8, 0.0, 0.45);
      lightCol = mix(lightCol, lightAccent, clamp(abs(waveOnly) * 0.42 * waveSlope, 0.0, 0.28));

      vec3 col = mix(darkCol, lightCol, u_light);

      // Soft cinema vignette in dark mode
      float vig = smoothstep(1.38, 0.32, length(v_uv - 0.5) * 1.42);
      col *= mix(0.80 + 0.20 * vig, 1.0, u_light);

      // Subtle optical film grain to eliminate 8-bit gradient banding
      float grain = hash12(gl_FragCoord.xy + fract(u_time * 13.7) * 97.0) - 0.5;
      col += grain * mix(0.016, 0.011, u_light);

      gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
    }
  `;

  function compileShader(gl: WebGLRenderingContext, type: number, src: string): WebGLShader | null {
    const shader = gl.createShader(type);
    if (!shader) return null;
    gl.shaderSource(shader, src);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      gl.deleteShader(shader);
      return null;
    }
    return shader;
  }

  function linkProgram(gl: WebGLRenderingContext, vsSrc: string, fsSrc: string): WebGLProgram | null {
    const vs = compileShader(gl, gl.VERTEX_SHADER, vsSrc);
    const fs = compileShader(gl, gl.FRAGMENT_SHADER, fsSrc);
    if (!vs || !fs) return null;
    const prog = gl.createProgram();
    if (!prog) return null;
    gl.attachShader(prog, vs);
    gl.attachShader(prog, fs);
    gl.linkProgram(prog);
    gl.deleteShader(vs);
    gl.deleteShader(fs);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) {
      gl.deleteProgram(prog);
      return null;
    }
    return prog;
  }

  onMount(() => {
    const canvas = canvasEl;
    if (!canvas) return;

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const isMobileTouch = window.matchMedia('(pointer: coarse)').matches;

    let disposed = false;
    let teardown: (() => void) | null = null;
    let idleTimer: ReturnType<typeof setTimeout> | null = null;
    let idleId: number | null = null;

    const setupFallback2D = () => {
      const ctx = canvas.getContext('2d');
      if (!ctx) return;
      const drawFallback = () => {
        const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
        const w = (canvas.width = Math.max(1, Math.floor(window.innerWidth * dpr)));
        const h = (canvas.height = Math.max(1, Math.floor(window.innerHeight * dpr)));
        const grad = ctx.createRadialGradient(w * 0.5, h * 0.35, 0, w * 0.5, h * 0.5, Math.max(w, h) * 0.75);
        if (isLight) {
          grad.addColorStop(0, '#fcfbf9');
          grad.addColorStop(1, '#efece6');
        } else {
          grad.addColorStop(0, '#0a0f17');
          grad.addColorStop(1, '#030405');
        }
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, w, h);
      };
      drawFallback();
      triggerLightRedraw = drawFallback;
      window.addEventListener('resize', drawFallback, { passive: true });
      teardown = () => {
        triggerLightRedraw = null;
        window.removeEventListener('resize', drawFallback);
      };
    };

    const bootWebGL = () => {
      if (disposed) return;
      const gl = canvas.getContext('webgl', {
        alpha: false,
        antialias: false,
        depth: false,
        stencil: false,
        powerPreference: 'low-power',
      });

      if (!gl) {
        setupFallback2D();
        return;
      }

    const simProg = linkProgram(gl, VERT_SRC, SIM_FRAG_SRC);
    const dispProg = linkProgram(gl, VERT_SRC, DISPLAY_FRAG_SRC);
    if (!simProg || !dispProg) {
      setupFallback2D();
      return;
    }

    const quadBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quadBuf);
    gl.bufferData(
      gl.ARRAY_BUFFER,
      new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]),
      gl.STATIC_DRAW,
    );

    const simW = isMobileTouch ? 160 : 240;
    let simH = Math.max(96, Math.round(simW * (window.innerHeight / Math.max(window.innerWidth, 1))));

    const createWaveTarget = (w: number, h: number) => {
      const tex = gl.createTexture();
      const fbo = gl.createFramebuffer();
      if (!tex || !fbo) return null;
      const zeroState = new Uint8Array(w * h * 4);
      for (let i = 0; i < zeroState.length; i += 4) {
        zeroState[i] = 128;
        zeroState[i + 1] = 0;
        zeroState[i + 2] = 128;
        zeroState[i + 3] = 0;
      }
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, zeroState);

      gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
      const complete = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      if (!complete) {
        gl.deleteTexture(tex);
        gl.deleteFramebuffer(fbo);
        return null;
      }
      return { tex, fbo };
    };

    let targetA = createWaveTarget(simW, simH);
    let targetB = createWaveTarget(simW, simH);
    if (!targetA || !targetB) {
      setupFallback2D();
      return;
    }

    const simLoc = {
      aPos: gl.getAttribLocation(simProg, 'a_pos'),
      uState: gl.getUniformLocation(simProg, 'u_state'),
      uTexel: gl.getUniformLocation(simProg, 'u_texel'),
      uAspect: gl.getUniformLocation(simProg, 'u_aspect'),
      uMouse: gl.getUniformLocation(simProg, 'u_mouse'),
      uPrevMouse: gl.getUniformLocation(simProg, 'u_prevMouse'),
      uSpeed: gl.getUniformLocation(simProg, 'u_speed'),
      uDrop: gl.getUniformLocation(simProg, 'u_drop'),
    };

    const dispLoc = {
      aPos: gl.getAttribLocation(dispProg, 'a_pos'),
      uWave: gl.getUniformLocation(dispProg, 'u_wave'),
      uWaveSize: gl.getUniformLocation(dispProg, 'u_waveSize'),
      uRes: gl.getUniformLocation(dispProg, 'u_res'),
      uTime: gl.getUniformLocation(dispProg, 'u_time'),
      uMouse: gl.getUniformLocation(dispProg, 'u_mouse'),
      uHover: gl.getUniformLocation(dispProg, 'u_hover'),
      uScroll: gl.getUniformLocation(dispProg, 'u_scroll'),
      uLight: gl.getUniformLocation(dispProg, 'u_light'),
    };

    let dpr = Math.min(window.devicePixelRatio || 1, isMobileTouch ? 1.0 : 1.5);
    let width = 1;
    let height = 1;

    let mouseNormX = 0.5;
    let mouseNormY = 0.5;
    let prevNormX = 0.5;
    let prevNormY = 0.5;
    let targetHover = 0;
    let hover = 0;
    let clickDrop = 0;
    let targetScroll = 0;
    let smoothScroll = 0;
    let smoothLight = lightFloat;
    let mobileActiveUntil = 0;
    let lastDrawMs = 0;

    const resize = () => {
      dpr = Math.min(window.devicePixelRatio || 1, isMobileTouch ? 1.0 : 1.5);
      const vw = canvas.clientWidth || window.innerWidth;
      const vh = canvas.clientHeight || window.innerHeight;
      width = Math.max(1, Math.floor(vw * dpr));
      height = Math.max(1, Math.floor(vh * dpr));
      if (canvas.width !== width || canvas.height !== height) {
        canvas.width = width;
        canvas.height = height;
      }
    };
    resize();

    const startMs = performance.now();
    let lastSimMs = startMs;
    const STEP_MS = 16.667;

    const stepSimulation = () => {
      const dx = mouseNormX - prevNormX;
      const dy = mouseNormY - prevNormY;
      const speed = targetHover > 0.1 ? Math.min(1.0, Math.hypot(dx, dy) * 32.0) : 0.0;
      const aspectX = width / Math.max(Math.min(width, height), 1);
      const aspectY = height / Math.max(Math.min(width, height), 1);

      gl.bindFramebuffer(gl.FRAMEBUFFER, targetB!.fbo);
      gl.viewport(0, 0, simW, simH);
      gl.useProgram(simProg);
      gl.bindBuffer(gl.ARRAY_BUFFER, quadBuf);
      gl.enableVertexAttribArray(simLoc.aPos);
      gl.vertexAttribPointer(simLoc.aPos, 2, gl.FLOAT, false, 0, 0);

      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, targetA!.tex);
      gl.uniform1i(simLoc.uState, 0);
      gl.uniform2f(simLoc.uTexel, 1 / simW, 1 / simH);
      gl.uniform2f(simLoc.uAspect, aspectX, aspectY);
      gl.uniform2f(simLoc.uMouse, mouseNormX, mouseNormY);
      gl.uniform2f(simLoc.uPrevMouse, prevNormX, prevNormY);
      gl.uniform1f(simLoc.uSpeed, speed);
      gl.uniform1f(simLoc.uDrop, clickDrop);

      gl.drawArrays(gl.TRIANGLES, 0, 6);

      const tmp = targetA;
      targetA = targetB;
      targetB = tmp;

      prevNormX = mouseNormX;
      prevNormY = mouseNormY;
      clickDrop *= 0.25;
      if (clickDrop < 0.01) clickDrop = 0;
    };

    const renderDisplay = (now: number) => {
      const elapsed = reduceMotion ? 4.2 : (now - startMs) * 0.001;
      hover += (targetHover - hover) * 0.08;
      smoothScroll += (targetScroll - smoothScroll) * 0.12;
      smoothLight = reduceMotion ? lightFloat : smoothLight + (lightFloat - smoothLight) * 0.12;

      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(0, 0, width, height);
      gl.useProgram(dispProg);
      gl.bindBuffer(gl.ARRAY_BUFFER, quadBuf);
      gl.enableVertexAttribArray(dispLoc.aPos);
      gl.vertexAttribPointer(dispLoc.aPos, 2, gl.FLOAT, false, 0, 0);

      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, targetA!.tex);
      gl.uniform1i(dispLoc.uWave, 0);
      gl.uniform2f(dispLoc.uWaveSize, simW, simH);
      gl.uniform2f(dispLoc.uRes, width, height);
      gl.uniform1f(dispLoc.uTime, elapsed);
      gl.uniform2f(dispLoc.uMouse, mouseNormX * width, mouseNormY * height);
      gl.uniform1f(dispLoc.uHover, hover);
      gl.uniform1f(dispLoc.uScroll, smoothScroll);
      gl.uniform1f(dispLoc.uLight, smoothLight);

      gl.drawArrays(gl.TRIANGLES, 0, 6);
    };

    let rafId = 0;
    const loop = (now: number) => {
      rafId = 0;
      if (document.hidden || reduceMotion) return;

      const inMobileBurst = isMobileTouch && now < mobileActiveUntil;
      const targetInterval = isMobileTouch ? (inMobileBurst ? 16 : 66) : 0;

      if (!targetInterval || now - lastDrawMs >= targetInterval) {
        lastDrawMs = now;
        const dt = Math.min(now - lastSimMs, STEP_MS * 3);
        let steps = Math.floor(dt / STEP_MS);
        if (steps > 0) {
          lastSimMs += steps * STEP_MS;
          while (steps-- > 0) stepSimulation();
        }
        renderDisplay(now);
      }

      rafId = requestAnimationFrame(loop);
    };

    const drawOnce = () => renderDisplay(performance.now());
    const wakeBurst = (durationMs = 2400) => {
      mobileActiveUntil = Math.max(mobileActiveUntil, performance.now() + durationMs);
    };
    triggerLightRedraw = () => {
      wakeBurst(800);
      if (reduceMotion) drawOnce();
    };

    const updateMouseNorm = (clientX: number, clientY: number) => {
      const vw = canvas.clientWidth || window.innerWidth || 1;
      const vh = canvas.clientHeight || window.innerHeight || 1;
      const nx = clientX / vw;
      const ny = 1.0 - clientY / vh;
      if (targetHover === 0) {
        prevNormX = nx;
        prevNormY = ny;
      }
      mouseNormX = nx;
      mouseNormY = ny;
    };

    const onPointerMove = (e: PointerEvent) => {
      updateMouseNorm(e.clientX, e.clientY);
      targetHover = 1;
      wakeBurst();
      if (reduceMotion) drawOnce();
    };

    const onPointerLeave = () => {
      targetHover = 0;
    };

    const onPointerDown = (e: PointerEvent) => {
      if (reduceMotion) return;
      updateMouseNorm(e.clientX, e.clientY);
      prevNormX = mouseNormX;
      prevNormY = mouseNormY;
      targetHover = 1;
      clickDrop = 1.0;
      wakeBurst(2800);
    };

    const onTouchStart = (e: TouchEvent) => {
      if (reduceMotion || !e.touches.length) return;
      const t = e.touches[0];
      updateMouseNorm(t.clientX, t.clientY);
      prevNormX = mouseNormX;
      prevNormY = mouseNormY;
      targetHover = 1;
      clickDrop = 0.85;
      wakeBurst(2600);
    };

    const onTouchMove = (e: TouchEvent) => {
      if (reduceMotion || !e.touches.length) return;
      const t = e.touches[0];
      updateMouseNorm(t.clientX, t.clientY);
      targetHover = 1;
      wakeBurst(2200);
    };

    const onScroll = () => {
      targetScroll = window.scrollY / Math.max(window.innerHeight, 1);
      wakeBurst(1400);
      if (reduceMotion) drawOnce();
    };

    const onResize = () => {
      resize();
      wakeBurst(600);
      if (reduceMotion) drawOnce();
    };

    const onVisibility = () => {
      if (!document.hidden && !reduceMotion && !rafId) {
        lastSimMs = performance.now();
        wakeBurst(1200);
        rafId = requestAnimationFrame(loop);
      }
    };

    window.addEventListener('pointermove', onPointerMove, { passive: true });
    document.addEventListener('mouseleave', onPointerLeave, { passive: true });
    window.addEventListener('pointerdown', onPointerDown, { passive: true });
    window.addEventListener('touchstart', onTouchStart, { passive: true });
    window.addEventListener('touchmove', onTouchMove, { passive: true });
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onResize, { passive: true });
    document.addEventListener('visibilitychange', onVisibility);

    if (reduceMotion) {
      drawOnce();
    } else {
      wakeBurst(1400);
      rafId = requestAnimationFrame(loop);
    }

    teardown = () => {
      triggerLightRedraw = null;
      if (rafId) cancelAnimationFrame(rafId);
      window.removeEventListener('pointermove', onPointerMove);
      document.removeEventListener('mouseleave', onPointerLeave);
      window.removeEventListener('pointerdown', onPointerDown);
      window.removeEventListener('touchstart', onTouchStart);
      window.removeEventListener('touchmove', onTouchMove);
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onResize);
      document.removeEventListener('visibilitychange', onVisibility);
      gl.deleteTexture(targetA!.tex);
      gl.deleteFramebuffer(targetA!.fbo);
      gl.deleteTexture(targetB!.tex);
      gl.deleteFramebuffer(targetB!.fbo);
      gl.deleteBuffer(quadBuf);
      gl.deleteProgram(simProg);
      gl.deleteProgram(dispProg);
    };
    };

    // Defer shader compilation & FBO allocation past first paint / hydration to keep mobile TBT minimal.
    if (typeof window.requestIdleCallback === 'function') {
      idleId = window.requestIdleCallback(bootWebGL, { timeout: 900 });
    } else {
      idleTimer = setTimeout(bootWebGL, 250);
    }

    return () => {
      disposed = true;
      if (idleId !== null && typeof window.cancelIdleCallback === 'function') {
        window.cancelIdleCallback(idleId);
      }
      if (idleTimer !== null) clearTimeout(idleTimer);
      teardown?.();
    };
  });
</script>

<canvas bind:this={canvasEl} class="backdrop-canvas" aria-hidden="true"></canvas>

<style>
  .backdrop-canvas {
    position: fixed;
    inset: 0;
    width: 100%;
    height: 100vh;
    height: 100lvh;
    z-index: -2;
    pointer-events: none;
    display: block;
  }
</style>
