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
    void main() {
      gl_Position = vec4(a_pos, 0.0, 1.0);
    }
  `;

  const FRAG_SRC = `
    precision highp float;

    uniform vec2 u_res;
    uniform float u_time;
    uniform vec2 u_mouse;
    uniform float u_hover;
    uniform vec2 u_click;
    uniform float u_pulse;
    uniform float u_scroll;
    uniform float u_light;

    // 2D Simplex noise (Stefan Gustavson / Ashima)
    vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec2 mod289(vec2 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec3 permute(vec3 x) { return mod289(((x * 34.0) + 1.0) * x); }

    float snoise(vec2 v) {
      const vec4 C = vec4(
        0.211324865405187,
        0.366025403784439,
        -0.577350269189626,
        0.024390243902439
      );
      vec2 i  = floor(v + dot(v, C.yy));
      vec2 x0 = v - i + dot(i, C.xx);
      vec2 i1 = (x0.x > x0.y) ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
      vec4 x12 = x0.xyxy + C.xxzz;
      x12.xy -= i1;
      i = mod289(i);
      vec3 p = permute(permute(i.y + vec3(0.0, i1.y, 1.0)) + i.x + vec3(0.0, i1.x, 1.0));
      vec3 m = max(0.5 - vec3(dot(x0, x0), dot(x12.xy, x12.xy), dot(x12.zw, x12.zw)), 0.0);
      m = m * m;
      m = m * m;
      vec3 x = 2.0 * fract(p * C.www) - 1.0;
      vec3 h = abs(x) - 0.5;
      vec3 ox = floor(x + 0.5);
      vec3 a0 = x - ox;
      m *= 1.79284291400159 - 0.85373472095314 * (a0 * a0 + h * h);
      vec3 g;
      g.x = a0.x * x0.x + h.x * x0.y;
      g.yz = a0.yz * x12.xz + h.yz * x12.yw;
      return 130.0 * dot(m, g);
    }

    float fbm(vec2 p) {
      float sum = 0.0;
      float amp = 0.55;
      mat2 rot = mat2(0.80, 0.60, -0.60, 0.80);
      sum += amp * snoise(p);
      p = rot * p * 1.92;
      amp *= 0.5;
      sum += amp * snoise(p);
      p = rot * p * 1.95;
      amp *= 0.5;
      sum += amp * snoise(p);
      return sum * 0.5 + 0.5;
    }

    // 4x4 recursive Bayer threshold matrix (WebGL1-portable, no integer bitwise ops)
    float m2(vec2 p) {
      return mod(2.0 * p.x + 3.0 * p.y, 4.0);
    }

    float bayer4(vec2 fragCoord) {
      vec2 c = floor(mod(fragCoord, 4.0));
      vec2 high = floor(c * 0.5);
      vec2 low = c - high * 2.0;
      float idx = 4.0 * m2(low) + m2(high);
      return (idx + 0.5) / 16.0;
    }

    void main() {
      float scale = max(min(u_res.x, u_res.y), 1.0);
      vec2 uv = gl_FragCoord.xy / u_res.xy;
      vec2 st = (gl_FragCoord.xy - 0.5 * u_res.xy) / scale;
      vec2 mouse = (u_mouse - 0.5 * u_res.xy) / scale;
      vec2 clickPos = (u_click - 0.5 * u_res.xy) / scale;

      // Subtle scroll drift + slow orbital flow
      st.y -= u_scroll * 0.16;
      mouse.y -= u_scroll * 0.16;
      clickPos.y -= u_scroll * 0.16;

      vec2 warp = vec2(
        snoise(st * 1.1 + vec2(u_time * 0.028, -u_time * 0.018)),
        snoise(st * 1.1 + vec2(-u_time * 0.022, u_time * 0.024) + 5.2)
      );
      float h = fbm(st * 1.45 + warp * 0.24 + vec2(u_time * 0.025, -u_time * 0.015));

      // Cursor gravity ridge + click radar pulse wave
      float dMouse = length(st - mouse);
      float mouseField = exp(-dMouse * dMouse * 6.5) * u_hover;
      h += mouseField * 0.20;

      float pulseActive = step(0.001, u_pulse) * (1.0 - step(1.0, u_pulse));
      float dClick = length(st - clickPos);
      float ring = exp(-pow((dClick - u_pulse * 1.35) * 11.0, 2.0)) * (1.0 - u_pulse) * pulseActive;
      h += ring * 0.16;

      // Topographic contour isolines + bolder index contours
      float minorPhase = fract(h * 14.0);
      float minorDist = min(minorPhase, 1.0 - minorPhase);
      float minorLine = 1.0 - smoothstep(0.0, 0.055, minorDist);

      float majorPhase = fract(h * 4.6667);
      float majorDist = min(majorPhase, 1.0 - majorPhase);
      float majorLine = 1.0 - smoothstep(0.0, 0.032, majorDist);

      // Tactile 2px Bayer ordered-dither shading on terrain crests + active waves
      float threshold = bayer4(gl_FragCoord.xy * 0.5);
      float crest = smoothstep(0.50, 0.92, h);
      float ditherBase = step(threshold, crest * 0.42);
      float ditherAccent = step(threshold, (mouseField * 0.65 + ring * 0.95) * 0.72);

      // Gentle readability fade near center viewport band so copy stays razor-crisp
      float edgeMask = mix(0.62, 1.0, smoothstep(0.15, 0.75, abs(uv.x - 0.5) * 2.0));

      vec3 darkBg = vec3(0.012, 0.016, 0.020);     // #030405
      vec3 lightBg = vec3(0.988, 0.984, 0.976);    // #fcfbf9

      vec3 darkLine = vec3(0.24, 0.30, 0.38);
      vec3 lightLine = vec3(0.16, 0.16, 0.19);

      vec3 darkAccent = vec3(1.0, 0.267, 0.0);     // #ff4400
      vec3 lightAccent = vec3(0.851, 0.255, 0.0);  // #d94100

      vec3 baseCol = mix(darkBg, lightBg, u_light);
      vec3 lineCol = mix(darkLine, lightLine, u_light);
      vec3 accentCol = mix(darkAccent, lightAccent, u_light);

      float lineStrength = (minorLine * 0.11 + majorLine * 0.21) * edgeMask;
      float ditherStrength = ditherBase * mix(0.045, 0.035, u_light) * edgeMask;
      float energy = clamp(mouseField * 0.85 + ring * 1.15, 0.0, 1.0);

      vec3 col = mix(baseCol, lineCol, lineStrength + ditherStrength);

      // Highlight contours & Bayer pixels inside the pointer field or pulse ring
      float accentMask = (minorLine * 0.38 + majorLine * 0.75 + ditherAccent * 0.18) * energy;
      col = mix(col, accentCol, clamp(accentMask, 0.0, 0.85));

      // Subtle atmospheric edge vignette in dark mode
      float vig = smoothstep(1.35, 0.35, length(uv - 0.5) * 1.45);
      col *= mix(0.76 + 0.24 * vig, 1.0, u_light);

      gl_FragColor = vec4(col, 1.0);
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

  onMount(() => {
    const canvas = canvasEl;
    if (!canvas) return;

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const gl = canvas.getContext('webgl', {
      alpha: false,
      antialias: false,
      depth: false,
      stencil: false,
      powerPreference: 'low-power',
    });

    if (!gl) {
      // Minimal Canvas2D fallback if WebGL is unavailable.
      const ctx = canvas.getContext('2d');
      if (!ctx) return;
      const drawFallback = () => {
        const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
        const w = (canvas.width = Math.max(1, Math.floor(window.innerWidth * dpr)));
        const h = (canvas.height = Math.max(1, Math.floor(window.innerHeight * dpr)));
        ctx.fillStyle = isLight ? '#fcfbf9' : '#030405';
        ctx.fillRect(0, 0, w, h);
        ctx.strokeStyle = isLight ? 'rgba(32, 32, 36, 0.07)' : 'rgba(148, 163, 184, 0.08)';
        ctx.lineWidth = 1;
        for (let i = 1; i <= 7; i++) {
          ctx.beginPath();
          const ry = h * (0.14 * i);
          ctx.moveTo(0, ry);
          ctx.bezierCurveTo(w * 0.33, ry - 48 * dpr, w * 0.66, ry + 48 * dpr, w, ry - 12 * dpr);
          ctx.stroke();
        }
      };
      drawFallback();
      triggerLightRedraw = drawFallback;
      window.addEventListener('resize', drawFallback, { passive: true });
      return () => {
        triggerLightRedraw = null;
        window.removeEventListener('resize', drawFallback);
      };
    }

    const vs = compileShader(gl, gl.VERTEX_SHADER, VERT_SRC);
    const fs = compileShader(gl, gl.FRAGMENT_SHADER, FRAG_SRC);
    if (!vs || !fs) return;

    const program = gl.createProgram();
    if (!program) return;
    gl.attachShader(program, vs);
    gl.attachShader(program, fs);
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      gl.deleteProgram(program);
      return;
    }
    gl.useProgram(program);

    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(
      gl.ARRAY_BUFFER,
      new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]),
      gl.STATIC_DRAW,
    );
    const aPos = gl.getAttribLocation(program, 'a_pos');
    gl.enableVertexAttribArray(aPos);
    gl.vertexAttribPointer(aPos, 2, gl.FLOAT, false, 0, 0);

    const uRes = gl.getUniformLocation(program, 'u_res');
    const uTime = gl.getUniformLocation(program, 'u_time');
    const uMouse = gl.getUniformLocation(program, 'u_mouse');
    const uHover = gl.getUniformLocation(program, 'u_hover');
    const uClick = gl.getUniformLocation(program, 'u_click');
    const uPulse = gl.getUniformLocation(program, 'u_pulse');
    const uScroll = gl.getUniformLocation(program, 'u_scroll');
    const uLight = gl.getUniformLocation(program, 'u_light');

    let dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    let width = 1;
    let height = 1;

    let targetMouseX = 0;
    let targetMouseY = 0;
    let mouseX = 0;
    let mouseY = 0;
    let targetHover = 0;
    let hover = 0;
    let clickX = 0;
    let clickY = 0;
    let pulseStart = -1;
    let targetScroll = 0;
    let smoothScroll = 0;

    const resize = () => {
      dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      width = Math.max(1, Math.floor(window.innerWidth * dpr));
      height = Math.max(1, Math.floor(window.innerHeight * dpr));
      if (canvas.width !== width || canvas.height !== height) {
        canvas.width = width;
        canvas.height = height;
        gl.viewport(0, 0, width, height);
      }
    };
    resize();

    const startMs = performance.now();

    const renderFrame = (now: number) => {
      const elapsed = reduceMotion ? 4.2 : (now - startMs) * 0.001;
      mouseX += (targetMouseX - mouseX) * 0.12;
      mouseY += (targetMouseY - mouseY) * 0.12;
      hover += (targetHover - hover) * 0.08;
      smoothScroll += (targetScroll - smoothScroll) * 0.12;

      let pulse = 0;
      if (pulseStart > 0 && !reduceMotion) {
        const p = (now - pulseStart) / 1350;
        if (p >= 1) {
          pulseStart = -1;
        } else {
          pulse = Math.max(0.002, p);
        }
      }

      gl.uniform2f(uRes, width, height);
      gl.uniform1f(uTime, elapsed);
      gl.uniform2f(uMouse, mouseX * dpr, height - mouseY * dpr);
      gl.uniform1f(uHover, hover);
      gl.uniform2f(uClick, clickX * dpr, height - clickY * dpr);
      gl.uniform1f(uPulse, pulse);
      gl.uniform1f(uScroll, smoothScroll);
      gl.uniform1f(uLight, lightFloat);
      gl.drawArrays(gl.TRIANGLES, 0, 6);
    };

    let rafId = 0;
    const loop = (now: number) => {
      rafId = 0;
      if (!document.hidden && !reduceMotion) {
        renderFrame(now);
        rafId = requestAnimationFrame(loop);
      }
    };

    const drawOnce = () => renderFrame(performance.now());
    triggerLightRedraw = () => {
      if (reduceMotion) drawOnce();
    };

    const onPointerMove = (e: PointerEvent) => {
      targetMouseX = e.clientX;
      targetMouseY = e.clientY;
      if (targetHover === 0) {
        mouseX = e.clientX;
        mouseY = e.clientY;
      }
      targetHover = 1;
      if (reduceMotion) drawOnce();
    };

    const onPointerLeave = () => {
      targetHover = 0;
    };

    const onPointerDown = (e: PointerEvent) => {
      if (reduceMotion) return;
      clickX = e.clientX;
      clickY = e.clientY;
      pulseStart = performance.now();
    };

    const onScroll = () => {
      targetScroll = window.scrollY / Math.max(window.innerHeight, 1);
      if (reduceMotion) drawOnce();
    };

    const onResize = () => {
      resize();
      if (reduceMotion) drawOnce();
    };

    const onVisibility = () => {
      if (!document.hidden && !reduceMotion && !rafId) {
        rafId = requestAnimationFrame(loop);
      }
    };

    window.addEventListener('pointermove', onPointerMove, { passive: true });
    document.addEventListener('mouseleave', onPointerLeave, { passive: true });
    window.addEventListener('pointerdown', onPointerDown, { passive: true });
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onResize, { passive: true });
    document.addEventListener('visibilitychange', onVisibility);

    if (reduceMotion) {
      drawOnce();
    } else {
      rafId = requestAnimationFrame(loop);
    }

    return () => {
      triggerLightRedraw = null;
      if (rafId) cancelAnimationFrame(rafId);
      window.removeEventListener('pointermove', onPointerMove);
      document.removeEventListener('mouseleave', onPointerLeave);
      window.removeEventListener('pointerdown', onPointerDown);
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onResize);
      document.removeEventListener('visibilitychange', onVisibility);
      gl.deleteBuffer(buf);
      gl.deleteProgram(program);
      gl.deleteShader(vs);
      gl.deleteShader(fs);
    };
  });
</script>

<canvas bind:this={canvasEl} class="backdrop-canvas" aria-hidden="true"></canvas>
<div class="backdrop-frame" aria-hidden="true"></div>

<style>
  .backdrop-canvas {
    position: fixed;
    inset: 0;
    width: 100%;
    height: 100vh;
    z-index: -2;
    pointer-events: none;
    display: block;
  }

  /* Subtle aerospace registration corners + border (no dots) */
  .backdrop-frame {
    position: fixed;
    inset: calc(var(--nav-height) + 16px) 20px 20px 20px;
    border: 1px dashed var(--field-frame);
    z-index: -1;
    pointer-events: none;
  }

  .backdrop-frame::after {
    content: "";
    position: absolute;
    inset: -1px;
    background-image:
      linear-gradient(var(--field-mark), var(--field-mark)),
      linear-gradient(var(--field-mark), var(--field-mark)),
      linear-gradient(var(--field-mark), var(--field-mark)),
      linear-gradient(var(--field-mark), var(--field-mark)),
      linear-gradient(var(--field-mark), var(--field-mark)),
      linear-gradient(var(--field-mark), var(--field-mark)),
      linear-gradient(var(--field-mark), var(--field-mark)),
      linear-gradient(var(--field-mark), var(--field-mark));
    background-repeat: no-repeat;
    background-size: 18px 1px, 1px 18px, 18px 1px, 1px 18px, 18px 1px, 1px 18px, 18px 1px, 1px 18px;
    background-position: 0 0, 0 0, 100% 0, 100% 0, 0 100%, 0 100%, 100% 100%, 100% 100%;
    pointer-events: none;
  }

  @media (max-width: 640px) {
    .backdrop-frame {
      inset: calc(var(--nav-height) + 12px) 12px 12px 12px;
    }
  }
</style>
