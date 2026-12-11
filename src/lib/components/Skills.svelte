<script lang="ts">
    import { onMount, tick } from "svelte";
    import { resolveMediaUrl, slugifyName } from "$lib/api/portfolio";
    import { SectionHeader } from "$lib/components/ui";
    import type { Certificate, PortfolioProject } from "$lib/types";

    interface SkillEntry {
        name: string;
        icon: string;
        level: string;
        projects?: string[];
        certificates?: string[];
    }

    interface SkillCategory {
        category: string;
        items: SkillEntry[];
    }

    interface Props {
        skills: SkillCategory[];
        projects?: PortfolioProject[];
        certificates?: Certificate[];
        onOpenProject?: (projectName: string) => void;
        onOpenCertificate?: (certTitle: string) => void;
    }

    let {
        skills,
        projects = [],
        certificates = [],
        onOpenProject,
        onOpenCertificate,
    }: Props = $props();

    type LayerId = "interface" | "services" | "data" | "systems";

    interface SkillMeta {
        layer: LayerId;
        role: string;
        proof: string;
        adr: string;
        neighbors: string[];
    }

    const GITHUB_REPO_URLS: Record<string, string> = {
        BeamSync: "https://github.com/PranavAgarkar07/BeamSync",
        "TaskVault Lite": "https://github.com/PranavAgarkar07/TaskVault-lite",
        KisanRakshak: "https://github.com/PranavAgarkar07/KisanRakshak",
        "BeamSync Mobile": "https://github.com/PranavAgarkar07/BeamSyncMobile",
        namolead: "https://github.com/PranavAgarkar07/namolead",
        CommunityPulse: "https://github.com/PranavAgarkar07/CommunityPulse",
        urlshortener: "https://github.com/PranavAgarkar07/urlshortener",
        AdvanceJavaProgramming: "https://github.com/PranavAgarkar07/AdvanceJavaProgramming",
        BookStore: "https://github.com/PranavAgarkar07/BookStore",
        customer_service_env: "https://github.com/PranavAgarkar07/customer_service_env",
        "golden-hour-ai": "https://github.com/PranavAgarkar07/golden-hour-ai",
        VidyaSetu: "https://github.com/PranavAgarkar07/VidyaSetu",
        openhuman: "https://github.com/PranavAgarkar07/openhuman",
        "data-analytics-internship": "https://github.com/PranavAgarkar07/data-analytics-internship",
        "90DaysDSAWithGATE": "https://github.com/PranavAgarkar07/90DaysDSAWithGATE",
        "dsa-practice": "https://github.com/PranavAgarkar07/dsa-practice",
        "wit-solapur-demo-site": "https://github.com/PranavAgarkar07/wit-solapur-demo-site",
        "web-dev-task-3": "https://github.com/PranavAgarkar07/web-dev-task-3",
        "apexplanet-task-2": "https://github.com/PranavAgarkar07/apexplanet-task-2",
        dotfiles: "https://github.com/PranavAgarkar07/dotfiles",
        Portfolio: "https://github.com/PranavAgarkar07/portfolio-svelte",
    };

    const CERT_SHORT_LABELS: Record<string, string> = {
        "Generative AI & Agentic Systems Engineering Internship": "Lenovo LEAP · AICTE",
        "Web Development Internship (HTML, CSS, JS)": "ApexPlanet Internship",
        "Machine Learning Foundation Certification": "Infosys · ML Foundation",
        "Web Development Fundamentals (Digital Badge)": "IBM · Web Dev",
        "Programming using Java": "Infosys · Java",
        "Explore Machine Learning using Python": "Infosys · ML Python",
        "Introduction to Kubernetes (LFS158)": "LF LFS158 · K8s",
        "Python Programming (AD141 · RHA v9.0)": "Red Hat · Python",
        "OpenShift Containers with Podman (DO188 · v4.18)": "Red Hat · Podman",
        "Linux Fundamentals (RH104 · v9.1)": "Red Hat · Linux",
        "GirlScript Summer of Code 2026": "GSSoC 2026",
        "Introduction to Git": "DataCamp · Git",
        "GitHub Foundations": "DataCamp · GitHub",
        "MongoDB Python Developer Path": "MongoDB · Python Path",
        "CRUD Operations in MongoDB (Skill Badge)": "MongoDB · CRUD Badge",
        "MongoDB Indexing Design Fundamentals (Skill Badge)": "MongoDB · Indexing Badge",
    };

    const SKILL_META: Record<string, SkillMeta> = {
        Svelte: {
            layer: "interface",
            role: "Reactive UI & Static Web",
            proof: "Built portfolio-svelte (Svelte 5 + SvelteKit static adapter + WebGL shaders + GSAP) & BeamSync desktop UI.",
            adr: "Drives reactive component state, WebGL/GSAP canvas lifecycles, and static prerendering with SWR CMS hydration.",
            neighbors: ["TypeScript", "JavaScript", "HTML5/CSS3", "Go", "Django REST"],
        },
        React: {
            layer: "interface",
            role: "Dashboards & Web Apps",
            proof: "Built TaskVault Lite UI (React 19 + axios + Framer Motion), KisanRakshak Leaflet/Recharts views, golden-hour-ai, & VidyaSetu.",
            adr: "Implements stateful dashboards, interactive geospatial charts, and JWT/OAuth authenticated client flows.",
            neighbors: ["TypeScript", "JavaScript", "HTML5/CSS3", "Django REST", "XGBoost / ML"],
        },
        "React Native": {
            layer: "interface",
            role: "Mobile App (Expo SDK 54)",
            proof: "Built CommunityPulse mobile app with React Native 0.81, Expo ~54, React Navigation, and expo-auth-session.",
            adr: "Pairs tabbed/stack navigation and OAuth sessions with live Firebase synchronization for iOS, Android, and EAS builds.",
            neighbors: ["JavaScript", "React", "Firebase"],
        },
        "Next.js": {
            layer: "interface",
            role: "Fullstack React Framework",
            proof: "Built VidyaSetu (Next.js 16 + Prisma + PostgreSQL) adaptive NCERT learning platform for GSSoC 2026.",
            adr: "Combines Next.js App Router, next-auth sessions, and Prisma PostgreSQL queries for quiz and study workflows.",
            neighbors: ["React", "TypeScript", "PostgreSQL", "Git"],
        },
        Kotlin: {
            layer: "interface",
            role: "Android Jetpack Compose",
            proof: "Built BeamSync Mobile (CameraX QR pairing, SAF/MediaStore picker, Material 3) & BookStore Android app.",
            adr: "Uses Jetpack Compose, Kotlin Serialization, CameraX, and reflection-based API 35+ hotspot detection for local Wi-Fi file transfers.",
            neighbors: ["Go", "Java", "HTML5/CSS3"],
        },
        TypeScript: {
            layer: "interface",
            role: "Typed Fullstack Contracts",
            proof: "Typed client APIs and models across portfolio-svelte, KisanRakshak, VidyaSetu, and BeamSync frontend.",
            adr: "Defines explicit TypeScript interfaces mirroring Django/DRF payloads, live telemetry responses, and Wagtail StreamField blocks.",
            neighbors: ["Svelte", "React", "JavaScript", "Next.js"],
        },
        JavaScript: {
            layer: "interface",
            role: "Browser Runtime & DOM Tooling",
            proof: "Powers interactive validation/UI tasks (apexplanet-task-2, web-dev-task-3), DOMPurify sanitization, and WebGL/Canvas rendering.",
            adr: "Handles DOM state transitions, localStorage persistence, fetch requests, and client-side HTML sanitization.",
            neighbors: ["TypeScript", "Svelte", "React", "React Native"],
        },
        "HTML5/CSS3": {
            layer: "interface",
            role: "Design Systems & Layouts",
            proof: "Aerospace Brutalist design tokens, critical CSS split, dual Dark/Light themes, wit-solapur-demo-site, & responsive grids.",
            adr: "Separates critical above-the-fold styles from deferred theme sheets using CSS custom properties and clamped responsive rules.",
            neighbors: ["Svelte", "React", "TypeScript"],
        },
        Python: {
            layer: "services",
            role: "Backend, Data & AI Runtime",
            proof: "Drives Django/Wagtail backends (portfolio, namolead, TaskVault Lite, KisanRakshak), FastAPI apps, data analytics, & MongoDB Python Path.",
            adr: "Shared backend runtime across DRF APIs, async django-q2/Celery workers, OpenEnv RL servers, and scikit-learn/XGBoost pipelines.",
            neighbors: ["Django", "Django REST", "FastAPI", "PyTorch", "XGBoost / ML", "PostgreSQL", "MongoDB"],
        },
        Django: {
            layer: "services",
            role: "Web Backend & Auth",
            proof: "Built namolead (Django 5.2 + email magic links), TaskVault Lite, KisanRakshak, and api.agarkar.tech (Django 6.1).",
            adr: "Provides relational ORM models, schema migrations, session/token authentication, and CSRF/XSS middleware protection.",
            neighbors: ["Python", "Django REST", "Wagtail", "PostgreSQL", "Docker"],
        },
        "Django REST": {
            layer: "services",
            role: "Encrypted & Throttled APIs",
            proof: "TaskVault Lite (DRF + SimpleJWT + Fernet encryption, 1,247 req/min), namolead, and portfolio /api/v1/ endpoints.",
            adr: "Enforces strict serializer validation, AnonRateThrottle abuse limits, and Fernet encrypted task persistence.",
            neighbors: ["Django", "Python", "Svelte", "React", "PostgreSQL"],
        },
        Wagtail: {
            layer: "services",
            role: "Headless & Editorial CMS",
            proof: "Powers namolead opportunity portal (Wagtail 6.4) & api.agarkar.tech headless API v2 (Wagtail 8.1).",
            adr: "Serves structured StreamField blocks stored in PostgreSQL jsonb via Wagtail API v2 while storing media in path-style S3 object storage.",
            neighbors: ["Django", "Django REST", "PostgreSQL", "Docker"],
        },
        FastAPI: {
            layer: "services",
            role: "Async REST & WebSocket APIs",
            proof: "Built customer_service_env (OpenEnv REST + WebSocket server) and golden-hour-ai real-time dispatch backend.",
            adr: "Handles WebSocket episode loops for agent evaluation in OpenEnv and async emergency dispatch endpoints in golden-hour-ai.",
            neighbors: ["Python", "PyTorch", "Docker", "Redis", "PostgreSQL"],
        },
        Go: {
            layer: "services",
            role: "LAN P2P Server & Worker Pools",
            proof: "BeamSync desktop app (Go + Wails v3 + HTTP/WebSocket LAN file transfer at 55 MB/s) & KisanRakshak Go 1.22 ingestion workers.",
            adr: "Runs concurrent file-streaming handlers and desktop bindings through Wails v3 with zero external cloud relay dependencies.",
            neighbors: ["Svelte", "Kotlin", "Linux", "C / C++"],
        },
        Java: {
            layer: "services",
            role: "Servlet & JVM Backends",
            proof: "Built urlshortener WAR web app (Java 8) & AdvanceJavaProgramming coursework; Infosys Programming using Java certified.",
            adr: "Implements typed service/DAO classes, servlet session authentication, and Maven WAR packaging for Tomcat 9.",
            neighbors: ["Spring MVC", "Kotlin", "MySQL", "C / C++"],
        },
        "Spring MVC": {
            layer: "services",
            role: "Servlet MVC & Hibernate ORM",
            proof: "Built urlshortener (Spring MVC 5.3.30, Hibernate 5.2, Spring JdbcTemplate, JSP/JSTL, Tomcat 9 WAR).",
            adr: "Separates DispatcherServlet request handlers, Hibernate entity mappings, and JdbcTemplate queries against MySQL 8.",
            neighbors: ["Java", "MySQL", "SQL"],
        },
        "C / C++": {
            layer: "services",
            role: "DSA & Memory Fundamentals",
            proof: "90DaysDSAWithGATE (C++ problem solutions) & dsa-practice (C data structures and pointer implementations).",
            adr: "Used for algorithmic complexity practice, standard library containers, and manual pointer/memory exercises.",
            neighbors: ["Go", "Java", "Linux"],
        },
        PostgreSQL: {
            layer: "data",
            role: "Relational & jsonb Persistence",
            proof: "Neon PostgreSQL pooled runtime + direct migrations, Wagtail jsonb StreamFields, KisanRakshak snapshots, VidyaSetu (Prisma + pg), & golden-hour-ai.",
            adr: "Stores transactional domain schemas, indexed jsonb StreamField blocks, and Prisma-managed relational models.",
            neighbors: ["Django", "Django REST", "Wagtail", "SQL", "XGBoost / ML"],
        },
        MongoDB: {
            layer: "data",
            role: "Document Model, Atlas & PyMongo",
            proof: "Completed MongoDB Python Developer Path (11 modules/certs) and Credly skill badges in CRUD & Indexing Design Fundamentals.",
            adr: "Covers PyMongo connectivity, Atlas Search, aggregation pipelines, multi-document ACID transactions, and compound index design.",
            neighbors: ["Python", "PostgreSQL", "Docker"],
        },
        Redis: {
            layer: "data",
            role: "Celery Broker & State Cache",
            proof: "Configured in golden-hour-ai (requirements.txt) alongside FastAPI, Celery workers, psycopg2-binary, and WebSockets.",
            adr: "Acts as the Celery message broker and fast cache layer for real-time accident detection and dispatch alerts.",
            neighbors: ["FastAPI", "Python", "PostgreSQL"],
        },
        MySQL: {
            layer: "data",
            role: "Servlet App Persistence",
            proof: "Powers urlshortener user accounts, 6-character short codes, and click tracking via Spring JdbcTemplate + Hibernate.",
            adr: "Initialized via schema.sql with relational foreign keys linking users to shortened URLs and click counts.",
            neighbors: ["Java", "Spring MVC", "SQL"],
        },
        Firebase: {
            layer: "data",
            role: "Firestore Realtime Sync",
            proof: "Powers CommunityPulse live volunteer feed storage and sync (firebase v12 in package.json).",
            adr: "Synchronizes volunteer requests and real-time community status updates directly to the React Native client.",
            neighbors: ["React Native", "JavaScript"],
        },
        SQL: {
            layer: "data",
            role: "Relational Schemas & Queries",
            proof: "Schema definitions, indexed lookups, and migrations across PostgreSQL (KisanRakshak, Portfolio, VidyaSetu) and MySQL (urlshortener).",
            adr: "Uses explicit schema migrations, parameterized queries, and indexed foreign keys across relational backends.",
            neighbors: ["PostgreSQL", "MySQL", "Django", "XGBoost / ML"],
        },
        PyTorch: {
            layer: "data",
            role: "OpenEnv RL & Agent Eval",
            proof: "Built customer_service_env for the Meta PyTorch OpenEnv Hackathon (~90% eval success across 6 scenarios & 6 deterministic tools).",
            adr: "Implements sequence-aware partial rewards and wrong-action penalties to evaluate multi-step LLM agents on OpenEnv.",
            neighbors: ["Python", "FastAPI", "XGBoost / ML"],
        },
        "XGBoost / ML": {
            layer: "data",
            role: "Explainable ML Scoring",
            proof: "KisanRakshak Crop Distress Index across 10 Vidarbha districts (XGBoost + SHAP) & Infosys ML certifications.",
            adr: "Scores 6 agricultural signals (price volatility, rainfall, NDVI, groundwater, debt, base rate) with SHAP attribution and PDF reports.",
            neighbors: ["Python", "PyTorch", "PostgreSQL", "React"],
        },
        Linux: {
            layer: "systems",
            role: "OSS Maintainer & Workstation OS",
            proof: "14 PRs merged to OpenHuman in 6 days (incl. Mesa 26 EGL Arch fix), AUR package (`beamsync-bin`), dotfiles, & Red Hat RH104.",
            adr: "Daily Arch Linux environment with dotfile setup, PKGBUILD packaging for BeamSync, and EGL/graphics debugging.",
            neighbors: ["Bash", "Docker", "Go", "Git"],
        },
        Docker: {
            layer: "systems",
            role: "Containerized App Packaging",
            proof: "Multi-stage Dockerfile (uv + python:3.12-slim) on namolead, Dockerfile (python:3.15-slim + Gunicorn) on portfolio backend, customer_service_env, & Red Hat DO188.",
            adr: "Packages Django, Wagtail, and OpenEnv FastAPI services with Gunicorn, WhiteNoise collectstatic, and isolated Python dependencies.",
            neighbors: ["Linux", "Django", "FastAPI", "K8s", "PostgreSQL"],
        },
        K8s: {
            layer: "systems",
            role: "Container Orchestration",
            proof: "Certified via The Linux Foundation Introduction to Kubernetes (LFS158, ID LF-knhdpkn204) & Red Hat OpenShift Containers with Podman (DO188).",
            adr: "Covers core Kubernetes workloads, pods, services, declarative manifests, and Podman/OpenShift container workflows.",
            neighbors: ["Docker", "Linux"],
        },
        Git: {
            layer: "systems",
            role: "Version Control & OSS Workflows",
            proof: "Maintained 25+ repositories, AUR releases, 14 merged OpenHuman PRs, GSSoC 2026, and DataCamp Git & GitHub Foundations track.",
            adr: "Follows branch/PR review workflows and scoped commits across personal projects and multi-contributor repositories.",
            neighbors: ["Linux", "Bash"],
        },
        Bash: {
            layer: "systems",
            role: "Shell & Build Automation",
            proof: "Automation scripts across BeamSync and dotfiles repositories.",
            adr: "Automates local environment setup, AUR packaging steps, and repeatable shell workflows.",
            neighbors: ["Linux", "Python", "Git"],
        },
    };

    const LAYERS: Array<{ id: LayerId; code: string; label: string }> = [
        { id: "interface", code: "L01", label: "Interface & Mobile" },
        { id: "services", code: "L02", label: "Backend & Runtime" },
        { id: "data", code: "L03", label: "Data, ML & Storage" },
        { id: "systems", code: "L04", label: "Systems & Cloud" },
    ];

    const ARCHITECTURE_EDGES: Array<[string, string]> = [
        ["Svelte", "Go"],
        ["Svelte", "Django REST"],
        ["React", "Django REST"],
        ["React", "XGBoost / ML"],
        ["React Native", "Firebase"],
        ["Kotlin", "Go"],
        ["TypeScript", "Svelte"],
        ["TypeScript", "React"],
        ["JavaScript", "React Native"],
        ["Django REST", "Django"],
        ["Wagtail", "Django"],
        ["Django", "Python"],
        ["FastAPI", "Python"],
        ["FastAPI", "Redis"],
        ["Python", "PyTorch"],
        ["Python", "XGBoost / ML"],
        ["Python", "MongoDB"],
        ["Django", "PostgreSQL"],
        ["PostgreSQL", "SQL"],
        ["Next.js", "React"],
        ["Next.js", "PostgreSQL"],
        ["Java", "Spring MVC"],
        ["Spring MVC", "MySQL"],
        ["Docker", "K8s"],
        ["Linux", "Docker"],
        ["Linux", "Go"],
        ["Linux", "Bash"],
        ["Git", "Linux"],
    ];

    const PROBLEM_SOLUTIONS = [
        {
            code: "SYS // 01",
            problem: "55 MB/s Offline LAN P2P Ecosystem",
            metric: "WiFi 5 Ceiling · AES-256-GCM · AUR",
            stack: ["Go", "Svelte", "Kotlin", "Linux"],
            decision: "Built BeamSync desktop (Go + Wails v3 + Svelte) & Android companion (Kotlin Compose + CameraX QR) with zero cloud relay.",
            project: "BeamSync",
        },
        {
            code: "API // 02",
            problem: "Encrypted Task Vault & Auth Gating",
            metric: "1,247 req/min · Fernet + JWT",
            stack: ["Python", "Django REST", "React", "PostgreSQL"],
            decision: "Combined DRF SimpleJWT/OAuth & Fernet field encryption in TaskVault Lite, plus Wagtail magic-link analytics in namolead.",
            project: "TaskVault Lite",
        },
        {
            code: "ML // 03",
            problem: "Explainable Geospatial Early Warning",
            metric: "10 Districts · SHAP + PDF Reports",
            stack: ["Python", "XGBoost / ML", "Go", "React", "PostgreSQL"],
            decision: "Paired Go 1.22 ingestion workers with XGBoost + SHAP feature attribution and downloadable district distress PDF reports in KisanRakshak.",
            project: "KisanRakshak",
        },
        {
            code: "CMS // 04",
            problem: "Headless CMS & Realtime Mobile",
            metric: "Neon jsonb + S3 · Wagtail + Expo",
            stack: ["Django", "Wagtail", "Svelte", "React Native", "Docker"],
            decision: "Built portfolio Wagtail 8 jsonb API v2 + S3 media storage, namolead (Wagtail 6.4 + magic links), and CommunityPulse (Expo + Firebase).",
            project: "namolead",
        },
        {
            code: "RL // 05",
            problem: "OpenEnv RL & Realtime Dispatch",
            metric: "~90% RL Success · FastAPI + Redis",
            stack: ["FastAPI", "PyTorch", "Redis", "Linux", "Git"],
            decision: "Built customer_service_env WebSocket RL rollouts for Meta PyTorch OpenEnv and Redis/Celery emergency dispatch in golden-hour-ai.",
            project: "customer_service_env",
        },
        {
            code: "WEB // 06",
            problem: "Adaptive Next.js Learning & JVM APIs",
            metric: "Next.js 16 + Prisma · Spring MVC WAR",
            stack: ["Next.js", "Java", "Spring MVC", "MySQL", "K8s"],
            decision: "Built VidyaSetu (Next.js + PostgreSQL for GSSoC 2026) and urlshortener (Spring MVC + Hibernate/MySQL on Tomcat 9).",
            project: "VidyaSetu",
        },
    ];

    function hasProof(skill: SkillEntry): boolean {
        return (
            (skill.projects?.length ?? 0) > 0 ||
            (skill.certificates?.length ?? 0) > 0
        );
    }

    let provenCategories = $derived.by<SkillCategory[]>(() =>
        skills
            .map((cat) => ({
                ...cat,
                items: cat.items.filter(hasProof),
            }))
            .filter((cat) => cat.items.length > 0),
    );

    let allSkills = $derived.by<Array<SkillEntry & { category: string }>>(() =>
        provenCategories.flatMap((cat) =>
            cat.items.map((item) => ({ ...item, category: cat.category })),
        ),
    );

    let skillMap = $derived.by(() => {
        const m = new Map<string, SkillEntry & { category: string }>();
        for (const s of allSkills) m.set(s.name, s);
        return m;
    });

    function layerFor(name: string, category: string): LayerId {
        if (SKILL_META[name]) return SKILL_META[name].layer;
        if (category.toLowerCase().includes("language")) return "services";
        if (category.toLowerCase().includes("backend")) return "systems";
        return "interface";
    }

    let skillsByLayer = $derived.by(() => {
        const grouped: Record<LayerId, Array<SkillEntry & { category: string }>> = {
            interface: [],
            services: [],
            data: [],
            systems: [],
        };
        for (const s of allSkills) {
            grouped[layerFor(s.name, s.category)].push(s);
        }
        return grouped;
    });

    let viewMode = $state<"topology" | "matrix">("topology");
    let categoryFilter = $state<string>("all");
    let selectedSkillName = $state<string>("Django REST");
    let hoveredSkillName = $state<string | null>(null);

    let focusedSkillName = $derived(hoveredSkillName || selectedSkillName);
    let activeSkill = $derived(
        skillMap.get(focusedSkillName) ??
            skillMap.get(selectedSkillName) ??
            allSkills[0] ??
            null,
    );

    let activeMeta = $derived<SkillMeta | null>(
        activeSkill ? (SKILL_META[activeSkill.name] ?? null) : null,
    );

    // Projects linked explicitly on skill entry (verified against portfolioData / GitHub repos)
    let linkedProjects = $derived.by<string[]>(() => {
        if (!activeSkill) return [];
        return [...new Set(activeSkill.projects ?? [])];
    });

    let linkedCertificates = $derived.by<string[]>(() => {
        if (!activeSkill) return [];
        return [...new Set(activeSkill.certificates ?? [])];
    });

    function resolveCertificate(title: string): Certificate | null {
        const needle = title.trim().toLowerCase();
        return (
            certificates.find((c) => c.title.trim().toLowerCase() === needle) ??
            certificates.find((c) => c.title.toLowerCase().includes(needle)) ??
            null
        );
    }

    function certShortLabel(title: string): string {
        return CERT_SHORT_LABELS[title] ?? title;
    }

    function certExternalHref(cert: Certificate | null): string | null {
        if (!cert) return null;
        if (cert.credential_url) return cert.credential_url;
        return resolveMediaUrl(cert.file_url) || null;
    }

    function openCertificateProof(title: string) {
        if (onOpenCertificate) {
            onOpenCertificate(title);
            return;
        }
        const cert = resolveCertificate(title);
        const href = certExternalHref(cert);
        if (href && typeof window !== "undefined") {
            window.open(href, "_blank", "noopener,noreferrer");
        }
    }

    function nodeProofBadge(skill: SkillEntry): string {
        if (skill.projects && skill.projects.length > 0) {
            return skill.projects[0];
        }
        if (skill.certificates && skill.certificates.length > 0) {
            return certShortLabel(skill.certificates[0]);
        }
        return "";
    }

    let connectedNodes = $derived.by<Set<string>>(() => {
        const set = new Set<string>();
        if (!activeSkill) return set;
        set.add(activeSkill.name);
        for (const [a, b] of ARCHITECTURE_EDGES) {
            if (a === activeSkill.name) set.add(b);
            if (b === activeSkill.name) set.add(a);
        }
        for (const n of activeMeta?.neighbors ?? []) set.add(n);
        return set;
    });

    // Dynamic SVG wires connecting actual DOM node centers cleanly across breakpoints
    let topoBoardEl = $state<HTMLDivElement | null>(null);
    let boardWidth = $state(800);
    let boardHeight = $state(420);

    interface WirePath {
        id: string;
        from: string;
        to: string;
        d: string;
        active: boolean;
    }

    let wirePaths = $state<WirePath[]>([]);

    function measureWires() {
        const board = topoBoardEl;
        if (!board || viewMode !== "topology") {
            wirePaths = [];
            return;
        }
        const br = board.getBoundingClientRect();
        if (br.width < 10 || br.height < 10) return;
        boardWidth = Math.round(br.width);
        boardHeight = Math.round(br.height);

        const pos = new Map<string, { x: number; y: number }>();
        const buttons = board.querySelectorAll<HTMLElement>("[data-skill-node]");
        for (const btn of buttons) {
            const name = btn.dataset.skillNode;
            if (!name) continue;
            const r = btn.getBoundingClientRect();
            pos.set(name, {
                x: r.left - br.left + r.width / 2,
                y: r.top - br.top + r.height / 2,
            });
        }

        const next: WirePath[] = [];
        for (const [from, to] of ARCHITECTURE_EDGES) {
            const p1 = pos.get(from);
            const p2 = pos.get(to);
            if (!p1 || !p2) continue;
            const dx = (p2.x - p1.x) * 0.45;
            const dy = (p2.y - p1.y) * 0.15;
            const d = `M ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} C ${(p1.x + dx).toFixed(1)} ${(p1.y + dy).toFixed(1)}, ${(p2.x - dx).toFixed(1)} ${(p2.y - dy).toFixed(1)}, ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
            const active =
                focusedSkillName === from || focusedSkillName === to;
            next.push({ id: `${from}__${to}`, from, to, d, active });
        }
        wirePaths = next;
    }

    $effect(() => {
        viewMode;
        focusedSkillName;
        allSkills.length;
        void tick().then(measureWires);
    });

    onMount(() => {
        const board = topoBoardEl;
        if (!board || typeof ResizeObserver === "undefined") {
            window.addEventListener("resize", measureWires, { passive: true });
            return () => window.removeEventListener("resize", measureWires);
        }
        const ro = new ResizeObserver(() => measureWires());
        ro.observe(board);
        return () => ro.disconnect();
    });

    function hasMatchingProject(name: string): boolean {
        const needle = slugifyName(name);
        return projects.some(
            (p) =>
                p.name.toLowerCase() === name.toLowerCase() ||
                (p.slug || slugifyName(p.name)) === needle,
        );
    }

    let matrixCategories = $derived(
        categoryFilter === "all"
            ? provenCategories
            : provenCategories.filter((c) => c.category === categoryFilter),
    );
</script>

{#snippet renderSkillIcon(skill: SkillEntry, cls: string)}
    {#if skill.icon === "custom:wagtail"}
        <svg
            class="{cls} sk-wagtail-svg"
            width="1em"
            height="1em"
            viewBox="0 0 24 24"
            fill="currentColor"
            aria-hidden="true"
        >
            <path d="M16.181 0c-2.64 0-4.11 1.969-4.732 3.313l-7.431 13.66l2.097-.392L2.263 24l2.688-.482l2.043-5.838c5.815 0 13.279-2.088 12.238-9.906c0 0-.634-3.151-4.743-2.302c-.417-1.42-.342-2.475.566-3.434c1.248-1.32 3.182-.596 3.182-.596l.002-1.087C17.559.057 16.906 0 16.181 0m2.417 2.523a.496.496 0 1 0 0 .99a.496.496 0 0 0 0-.99M20.1 3.552l-1.292 1.574h2.93zm-3.726 4.79l.303.01l-.04.55l-.038.29c-.014.104-.025.218-.05.338l-.075.383l-.106.42c-.042.144-.094.293-.143.448a14 14 0 0 1-.186.468l-.113.237l-.058.12l-.066.12l-.134.24l-.152.235l-.077.119l-.085.114q-.085.116-.174.23c-.126.148-.25.3-.39.438c-.134.146-.285.276-.432.41l-.23.19c-.077.065-.16.12-.24.18a8 8 0 0 1-1.01.626c-.347.181-.697.344-1.044.477q-.521.204-1.013.351c-.325.1-.636.183-.924.255c-.576.142-1.06.24-1.4.307L7.963 16l.531-.115c.338-.076.82-.184 1.391-.34c.286-.078.594-.168.915-.276c.322-.105.657-.23.997-.373c.341-.14.683-.31 1.022-.496a8 8 0 0 0 .978-.64c.076-.06.157-.116.23-.181l.221-.191c.14-.135.284-.265.41-.41c.134-.137.25-.288.369-.433q.084-.114.163-.228l.08-.112l.072-.117l.141-.231l.124-.235l.061-.115l.053-.118l.103-.232q.091-.233.17-.455c.043-.151.09-.296.126-.436l.094-.408l.062-.372c.022-.116.03-.227.042-.329l.03-.28z" />
        </svg>
    {:else}
        <i class="{skill.icon} {cls}" aria-hidden="true"></i>
    {/if}
{/snippet}

<section id="skills" class="section-container snap-section-content">
    <SectionHeader title="Technical Proficiency" animate />

    <div class="sk-toolbar">
        <div class="sk-summary">
            <span class="sk-kicker">VERIFIED STACK // {allSkills.length} PROVEN TECHNOLOGIES</span>
            <span class="sk-sub">
                {viewMode === "topology"
                    ? "Every listed skill is backed by a shipped repository or issued credential — click to open proof"
                    : "Engineering problems solved & verified project/certificate links per skill"}
            </span>
        </div>

        <div class="sk-switch" role="group" aria-label="Skills visualization mode">
            <button
                type="button"
                class="sk-switch-btn"
                class:active={viewMode === "topology"}
                aria-pressed={viewMode === "topology"}
                onclick={() => (viewMode = "topology")}
            >
                Topology Map
            </button>
            <button
                type="button"
                class="sk-switch-btn"
                class:active={viewMode === "matrix"}
                aria-pressed={viewMode === "matrix"}
                onclick={() => (viewMode = "matrix")}
            >
                Problem Matrix
            </button>
        </div>
    </div>

    {#if viewMode === "topology"}
        <div class="sk-workspace">
            <!-- Left: 4-Layer Interactive Stack Schematic + SVG Signal Wires -->
            <div class="topo-board" bind:this={topoBoardEl}>
                <svg
                    class="topo-wires"
                    viewBox="0 0 {boardWidth} {boardHeight}"
                    preserveAspectRatio="none"
                    aria-hidden="true"
                >
                    {#each wirePaths as wire (wire.id)}
                        <path
                            d={wire.d}
                            class="wire-line"
                            class:active={wire.active}
                        />
                    {/each}
                </svg>

                <div class="topo-layers">
                    {#each LAYERS as layer (layer.id)}
                        {@const layerItems = skillsByLayer[layer.id]}
                        {#if layerItems.length > 0}
                            <div class="topo-layer">
                                <div class="layer-label">
                                    <span class="layer-code">{layer.code}</span>
                                    <span class="layer-name">{layer.label}</span>
                                </div>
                                <div class="layer-nodes">
                                    {#each layerItems as skill (skill.name)}
                                        {@const isSelected = activeSkill?.name === skill.name}
                                        {@const isLinked = connectedNodes.has(skill.name)}
                                        {@const badge = nodeProofBadge(skill)}
                                        <button
                                            type="button"
                                            data-skill-node={skill.name}
                                            class="sk-node"
                                            class:selected={isSelected}
                                            class:linked={!isSelected && isLinked}
                                            class:dimmed={!!activeSkill && !isLinked}
                                            aria-pressed={selectedSkillName === skill.name}
                                            onclick={() => (selectedSkillName = skill.name)}
                                            onmouseenter={() => (hoveredSkillName = skill.name)}
                                            onmouseleave={() => (hoveredSkillName = null)}
                                        >
                                            {@render renderSkillIcon(skill, "sk-node-icon")}
                                            <span class="sk-node-name">{skill.name}</span>
                                            {#if badge}
                                                <span class="sk-node-proof">{badge}</span>
                                            {/if}
                                        </button>
                                    {/each}
                                </div>
                            </div>
                        {/if}
                    {/each}
                </div>
            </div>

            <!-- Right: Proof Trace Inspector -->
            {#if activeSkill}
                <aside class="sk-inspector" aria-live="polite">
                    <div class="insp-head">
                        <div class="insp-title-row">
                            {@render renderSkillIcon(activeSkill, "insp-icon")}
                            <div>
                                <span class="insp-cat">{activeSkill.category}</span>
                                <h3 class="insp-name">{activeSkill.name}</h3>
                            </div>
                        </div>
                        <span class="insp-role">{activeMeta?.role || activeSkill.level}</span>
                    </div>

                    <div class="insp-section">
                        <span class="insp-label">Production Proof</span>
                        <p class="insp-text">
                            {activeMeta?.proof || `Applied across ${activeSkill.category.toLowerCase()} workflows (${activeSkill.level}).`}
                        </p>
                    </div>

                    {#if activeMeta?.adr}
                        <div class="insp-adr">
                            <span class="insp-label">Architecture Decision (Why)</span>
                            <p class="insp-text">{activeMeta.adr}</p>
                        </div>
                    {/if}

                    {#if linkedProjects.length > 0}
                        <div class="insp-section">
                            <span class="insp-label">Project Proof (Shipped Repos)</span>
                            <div class="insp-chips">
                                {#each linkedProjects as projName}
                                    {@const repoUrl = GITHUB_REPO_URLS[projName]}
                                    {#if onOpenProject && hasMatchingProject(projName)}
                                        <span class="insp-proj-group">
                                            <button
                                                type="button"
                                                class="insp-proj-btn"
                                                onclick={() => onOpenProject(projName)}
                                            >
                                                <span>{projName}</span>
                                                <span aria-hidden="true">&#8599;</span>
                                            </button>
                                            {#if repoUrl}
                                                <a
                                                    href={repoUrl}
                                                    target="_blank"
                                                    rel="noopener noreferrer"
                                                    class="insp-repo-link"
                                                    title="Open {projName} repository on GitHub"
                                                    aria-label="Open {projName} repository on GitHub"
                                                >
                                                    GitHub &#8599;
                                                </a>
                                            {/if}
                                        </span>
                                    {:else if repoUrl}
                                        <a
                                            href={repoUrl}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            class="insp-proj-btn"
                                        >
                                            <span>{projName}</span>
                                            <span aria-hidden="true">&#8599;</span>
                                        </a>
                                    {/if}
                                {/each}
                            </div>
                        </div>
                    {/if}

                    {#if linkedCertificates.length > 0}
                        <div class="insp-section">
                            <span class="insp-label">Certificate Proof</span>
                            <div class="insp-chips">
                                {#each linkedCertificates as certTitle}
                                    {@const cert = resolveCertificate(certTitle)}
                                    {@const extHref = certExternalHref(cert)}
                                    <span class="insp-proj-group">
                                        <button
                                            type="button"
                                            class="insp-cert-btn"
                                            onclick={() => openCertificateProof(certTitle)}
                                        >
                                            <span>Cert: {certShortLabel(certTitle)}</span>
                                            <span aria-hidden="true">&#8599;</span>
                                        </button>
                                        {#if extHref}
                                            <a
                                                href={extHref}
                                                target="_blank"
                                                rel="noopener noreferrer"
                                                class="insp-repo-link"
                                                title="Open credential document"
                                                aria-label="Open {certTitle} credential"
                                            >
                                                {cert?.credential_url ? "Verify" : "PDF"} &#8599;
                                            </a>
                                        {/if}
                                    </span>
                                {/each}
                            </div>
                        </div>
                    {/if}

                    <div class="insp-section">
                        <span class="insp-label">Connected Ecosystem</span>
                        <div class="insp-chips">
                            {#each [...connectedNodes].filter((n) => n !== activeSkill?.name && skillMap.has(n)) as neighbor}
                                <button
                                    type="button"
                                    class="insp-neighbor-btn"
                                    onclick={() => (selectedSkillName = neighbor)}
                                >
                                    {neighbor}
                                </button>
                            {/each}
                        </div>
                    </div>
                </aside>
            {/if}
        </div>
    {:else}
        <!-- View 2: Problem-to-Stack Cards + Complete Searchable Index -->
        <div class="matrix-problems">
            {#each PROBLEM_SOLUTIONS as item (item.code)}
                <div class="problem-card">
                    <div class="problem-top">
                        <span class="problem-code">{item.code}</span>
                        <span class="problem-metric">{item.metric}</span>
                    </div>
                    <h3 class="problem-title">{item.problem}</h3>
                    <p class="problem-decision">{item.decision}</p>
                    <div class="problem-stack">
                        {#each item.stack as tech}
                            <button
                                type="button"
                                class="problem-tech-chip"
                                onclick={() => {
                                    selectedSkillName = tech;
                                    viewMode = "topology";
                                }}
                            >
                                {tech}
                            </button>
                        {/each}
                        {#if onOpenProject && hasMatchingProject(item.project)}
                            <button
                                type="button"
                                class="problem-open-proj"
                                onclick={() => onOpenProject(item.project)}
                            >
                                Inspect {item.project} &#8599;
                            </button>
                        {:else if GITHUB_REPO_URLS[item.project]}
                            <a
                                href={GITHUB_REPO_URLS[item.project]}
                                target="_blank"
                                rel="noopener noreferrer"
                                class="problem-open-proj"
                            >
                                Repo: {item.project} &#8599;
                            </a>
                        {/if}
                    </div>
                </div>
            {/each}
        </div>

        <div class="matrix-filter-row" role="group" aria-label="Filter skill categories">
            <button
                type="button"
                class="mf-pill"
                aria-pressed={categoryFilter === "all"}
                onclick={() => (categoryFilter = "all")}
            >
                All ({allSkills.length})
            </button>
            {#each provenCategories as cat}
                <button
                    type="button"
                    class="mf-pill"
                    aria-pressed={categoryFilter === cat.category}
                    onclick={() => (categoryFilter = cat.category)}
                >
                    {cat.category} ({cat.items.length})
                </button>
            {/each}
        </div>

        <div class="matrix-index">
            {#each matrixCategories as category (category.category)}
                <div class="matrix-cat-block">
                    <h4 class="matrix-cat-head">{category.category}</h4>
                    <div class="matrix-items">
                        {#each category.items as skill (skill.name)}
                            {@const meta = SKILL_META[skill.name]}
                            <div class="matrix-skill-card">
                                <button
                                    type="button"
                                    class="ms-focus-btn"
                                    onclick={() => {
                                        selectedSkillName = skill.name;
                                        viewMode = "topology";
                                    }}
                                    title="Inspect {skill.name} dependencies in Topology Map"
                                >
                                    {@render renderSkillIcon(skill, "ms-icon")}
                                    <span class="ms-name">{skill.name}</span>
                                    <span class="ms-role">{meta?.role || skill.level}</span>
                                </button>

                                <div class="ms-proof-links">
                                    {#each skill.projects ?? [] as projName}
                                        {@const repoUrl = GITHUB_REPO_URLS[projName]}
                                        {#if onOpenProject && hasMatchingProject(projName)}
                                            <button
                                                type="button"
                                                class="ms-proof-link"
                                                onclick={() => onOpenProject(projName)}
                                            >
                                                {projName} &#8599;
                                            </button>
                                        {:else if repoUrl}
                                            <a
                                                href={repoUrl}
                                                target="_blank"
                                                rel="noopener noreferrer"
                                                class="ms-proof-link"
                                            >
                                                {projName} &#8599;
                                            </a>
                                        {/if}
                                    {/each}

                                    {#each skill.certificates ?? [] as certTitle}
                                        <button
                                            type="button"
                                            class="ms-proof-link cert"
                                            onclick={() => openCertificateProof(certTitle)}
                                        >
                                            Cert: {certShortLabel(certTitle)} &#8599;
                                        </button>
                                    {/each}
                                </div>
                            </div>
                        {/each}
                    </div>
                </div>
            {/each}
        </div>
    {/if}
</section>

<style>
    .sk-toolbar {
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        gap: 1rem;
        flex-wrap: wrap;
        margin: 1.25rem 0 1.35rem;
        padding-bottom: 0.9rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }

    .sk-summary {
        display: flex;
        flex-direction: column;
        gap: 0.25rem;
    }

    .sk-kicker {
        font-family: var(--font-heading);
        font-size: 0.66rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        color: var(--accent, #ff4400);
    }

    .sk-sub {
        font-size: 0.82rem;
        color: var(--text-muted);
    }

    .sk-switch {
        display: inline-flex;
        border: 1px solid rgba(255, 255, 255, 0.14);
    }

    .sk-switch-btn {
        appearance: none;
        background: transparent;
        border: none;
        color: var(--text-muted);
        font-family: var(--font-heading);
        font-size: 0.62rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        padding: 0.48rem 0.9rem;
        cursor: pointer;
        transition: background 0.15s, color 0.15s;
    }

    .sk-switch-btn.active {
        background: var(--accent, #ff4400);
        color: #000;
    }

    /* ── Topology + Inspector Layout ── */
    .sk-workspace {
        display: grid;
        grid-template-columns: minmax(0, 1.5fr) minmax(290px, 1fr);
        gap: 1.25rem;
        align-items: start;
    }

    .topo-board {
        position: relative;
        background: rgba(11, 16, 24, 0.88);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-left: 4px solid rgba(255, 68, 0, 0.55);
        padding: 1.25rem;
        overflow: hidden;
    }

    .topo-wires {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: 1;
    }

    .wire-line {
        fill: none;
        stroke: rgba(255, 255, 255, 0.08);
        stroke-width: 1.25;
        transition: stroke 0.2s ease, stroke-width 0.2s ease, opacity 0.2s ease;
    }

    .wire-line.active {
        stroke: var(--accent, #ff4400);
        stroke-width: 2;
        stroke-dasharray: 6 5;
        animation: wireFlow 1.2s linear infinite;
    }

    @keyframes wireFlow {
        from { stroke-dashoffset: 22; }
        to { stroke-dashoffset: 0; }
    }

    .topo-layers {
        position: relative;
        z-index: 2;
        display: flex;
        flex-direction: column;
        gap: 1rem;
    }

    .topo-layer {
        display: grid;
        grid-template-columns: 155px 1fr;
        gap: 0.85rem;
        align-items: center;
        padding: 0.65rem 0;
        border-bottom: 1px dashed rgba(255, 255, 255, 0.07);
    }

    .topo-layer:last-child {
        border-bottom: none;
    }

    .layer-label {
        display: flex;
        flex-direction: column;
        gap: 0.12rem;
    }

    .layer-code {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.64rem;
        color: var(--accent, #ff4400);
        letter-spacing: 0.1em;
    }

    .layer-name {
        font-family: var(--font-heading);
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--text-secondary);
    }

    .layer-nodes {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem;
    }

    .sk-node {
        appearance: none;
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.46rem 0.78rem;
        background: #0d131d;
        border: 1px solid rgba(255, 255, 255, 0.14);
        color: var(--text-primary);
        font-family: var(--font-body);
        font-size: 0.8rem;
        font-weight: 600;
        cursor: pointer;
        transition:
            border-color 0.18s ease,
            background 0.18s ease,
            transform 0.18s ease,
            opacity 0.18s ease,
            box-shadow 0.18s ease;
    }

    .sk-node:hover,
    .sk-node:focus-visible {
        border-color: var(--accent, #ff4400);
        transform: translateY(-2px);
        outline: none;
    }

    .sk-node.selected {
        background: rgba(255, 68, 0, 0.16);
        border-color: var(--accent, #ff4400);
        box-shadow: 3px 3px 0 var(--accent, #ff4400);
        color: #fff;
    }

    .sk-node.linked {
        border-color: rgba(255, 68, 0, 0.55);
        background: rgba(255, 68, 0, 0.06);
    }

    .sk-node.dimmed {
        opacity: 0.42;
    }

    .sk-node-icon {
        font-size: 1rem;
        line-height: 1;
        flex-shrink: 0;
    }

    .sk-wagtail-svg {
        color: #43b1b0 !important;
        display: inline-block;
        vertical-align: middle;
    }

    /* Dark-mode legibility overrides for naturally dark Devicon brand colors */
    :global(.devicon-django-plain.colored) { color: #44b78b; }
    :global(.devicon-djangorest-plain.colored) { color: #ef4444; }
    :global(.devicon-bash-plain.colored) { color: #89e051; }
    :global(.devicon-linux-plain.colored) { color: #fcc624; }
    :global(.devicon-nextjs-plain.colored) { color: #ffffff; }
    :global(.devicon-cplusplus-plain.colored) { color: #659ad2; }
    :global(.devicon-azuresqldatabase-plain.colored) { color: #38bdf8; }
    :global(.devicon-postgresql-plain.colored) { color: #60a5fa; }
    :global(.devicon-mysql-plain.colored) { color: #38bdf8; }

    :global(body.light-mode .devicon-django-plain.colored) { color: #092e20; }
    :global(body.light-mode .devicon-djangorest-plain.colored) { color: #a30000; }
    :global(body.light-mode .devicon-bash-plain.colored) { color: #293138; }
    :global(body.light-mode .devicon-linux-plain.colored) { color: #111111; }
    :global(body.light-mode .devicon-nextjs-plain.colored) { color: #000000; }
    :global(body.light-mode .devicon-cplusplus-plain.colored) { color: #004482; }
    :global(body.light-mode .devicon-azuresqldatabase-plain.colored) { color: #005ba1; }
    :global(body.light-mode .devicon-postgresql-plain.colored) { color: #336791; }
    :global(body.light-mode .devicon-mysql-plain.colored) { color: #00618a; }

    .sk-node-proof {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.6rem;
        font-weight: 500;
        color: rgba(255, 255, 255, 0.56);
        border-left: 1px solid rgba(255, 255, 255, 0.14);
        padding-left: 0.42rem;
        max-width: 118px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }

    .sk-node.selected .sk-node-proof {
        color: rgba(255, 255, 255, 0.85);
        border-left-color: rgba(255, 255, 255, 0.3);
    }

    /* ── Proof Trace Inspector ── */
    .sk-inspector {
        background: #0d131c;
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-top: 3px solid var(--accent, #ff4400);
        padding: 1.25rem;
        display: flex;
        flex-direction: column;
        gap: 1.05rem;
        box-shadow: 6px 6px 0 rgba(0, 0, 0, 0.55);
    }

    .insp-head {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        gap: 0.75rem;
        padding-bottom: 0.9rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }

    .insp-title-row {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }

    .insp-icon {
        font-size: 1.85rem;
        color: var(--accent, #ff4400);
    }

    .insp-cat {
        display: block;
        font-size: 0.6rem;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: var(--text-muted);
    }

    .insp-name {
        margin: 0.1rem 0 0;
        font-family: var(--font-heading);
        font-size: 1.3rem;
        color: var(--text-primary);
    }

    .insp-role {
        font-size: 0.65rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--accent, #ff4400);
        border: 1px solid rgba(255, 68, 0, 0.4);
        background: rgba(255, 68, 0, 0.08);
        padding: 0.2rem 0.5rem;
        white-space: nowrap;
    }

    .insp-section {
        display: flex;
        flex-direction: column;
        gap: 0.35rem;
    }

    .insp-adr {
        padding: 0.75rem 0.9rem;
        border-left: 3px solid var(--accent, #ff4400);
        background: rgba(255, 255, 255, 0.03);
    }

    .insp-label {
        font-family: var(--font-heading);
        font-size: 0.62rem;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: var(--text-muted);
    }

    .insp-text {
        margin: 0.2rem 0 0;
        font-size: 0.86rem;
        line-height: 1.55;
        color: var(--text-secondary);
    }

    .insp-chips {
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
        margin-top: 0.15rem;
    }

    .insp-proj-group {
        display: inline-flex;
        align-items: stretch;
    }

    .insp-proj-btn,
    .insp-cert-btn,
    .insp-repo-link,
    .insp-neighbor-btn {
        appearance: none;
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.36rem 0.68rem;
        font-size: 0.74rem;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
        transition: border-color 0.15s, color 0.15s, background 0.15s;
    }

    .insp-proj-btn {
        background: rgba(255, 68, 0, 0.1);
        border: 1px solid rgba(255, 68, 0, 0.45);
        color: var(--accent, #ff4400);
    }

    .insp-proj-btn:hover {
        background: var(--accent, #ff4400);
        color: #000;
    }

    .insp-cert-btn {
        background: rgba(52, 211, 153, 0.08);
        border: 1px solid rgba(52, 211, 153, 0.42);
        color: #34d399;
    }

    .insp-cert-btn:hover {
        background: #34d399;
        color: #000;
    }

    .insp-repo-link {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.18);
        border-left: none;
        color: var(--text-secondary);
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.66rem;
    }

    .insp-repo-link:hover {
        border-color: var(--accent, #ff4400);
        color: var(--text-primary);
        background: rgba(255, 68, 0, 0.1);
    }

    .insp-neighbor-btn {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.15);
        color: var(--text-secondary);
    }

    .insp-neighbor-btn:hover {
        border-color: var(--accent, #ff4400);
        color: var(--text-primary);
    }

    /* ── View 2: Problem-to-Stack Matrix ── */
    .matrix-problems {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 1.1rem;
        margin-bottom: 1.75rem;
    }

    .problem-card {
        background: rgba(13, 19, 28, 0.9);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-left: 4px solid var(--accent, #ff4400);
        padding: 1.2rem;
        display: flex;
        flex-direction: column;
        gap: 0.55rem;
    }

    .problem-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.5rem;
        flex-wrap: wrap;
    }

    .problem-code {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.66rem;
        color: var(--accent, #ff4400);
        letter-spacing: 0.1em;
    }

    .problem-metric {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.66rem;
        color: #34d399;
        border: 1px solid rgba(52, 211, 153, 0.3);
        background: rgba(52, 211, 153, 0.07);
        padding: 2px 6px;
    }

    .problem-title {
        margin: 0;
        font-family: var(--font-heading);
        font-size: 1.08rem;
        color: var(--text-primary);
    }

    .problem-decision {
        margin: 0;
        font-size: 0.84rem;
        color: var(--text-secondary);
        line-height: 1.5;
    }

    .problem-stack {
        display: flex;
        flex-wrap: wrap;
        gap: 0.4rem;
        margin-top: auto;
        padding-top: 0.35rem;
    }

    .problem-tech-chip,
    .problem-open-proj {
        appearance: none;
        cursor: pointer;
        font-size: 0.7rem;
        padding: 0.25rem 0.55rem;
        border: 1px solid rgba(255, 255, 255, 0.16);
        background: rgba(255, 255, 255, 0.03);
        color: var(--text-secondary);
    }

    .problem-tech-chip:hover {
        border-color: var(--accent, #ff4400);
        color: var(--text-primary);
    }

    .problem-open-proj {
        margin-left: auto;
        border-color: rgba(255, 68, 0, 0.45);
        color: var(--accent, #ff4400);
        text-decoration: none;
    }

    .problem-open-proj:hover {
        background: var(--accent, #ff4400);
        color: #000;
    }

    .matrix-filter-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.4rem;
        margin-bottom: 1rem;
    }

    .mf-pill {
        appearance: none;
        cursor: pointer;
        font-family: var(--font-heading);
        font-size: 0.62rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        padding: 0.4rem 0.78rem;
        background: transparent;
        border: 1px solid rgba(255, 255, 255, 0.14);
        color: var(--text-muted);
    }

    .mf-pill[aria-pressed="true"] {
        border-color: var(--accent, #ff4400);
        color: var(--accent, #ff4400);
        background: rgba(255, 68, 0, 0.08);
    }

    .matrix-index {
        display: flex;
        flex-direction: column;
        gap: 1.1rem;
    }

    .matrix-cat-head {
        margin: 0 0 0.5rem;
        font-family: var(--font-heading);
        font-size: 0.74rem;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: var(--accent, #ff4400);
    }

    .matrix-items {
        border: 1px solid rgba(255, 255, 255, 0.1);
        background: rgba(11, 16, 24, 0.84);
        display: flex;
        flex-direction: column;
    }

    .matrix-skill-card {
        border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        padding: 0.65rem 0.9rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.85rem;
        flex-wrap: wrap;
    }

    .matrix-skill-card:last-child {
        border-bottom: none;
    }

    .matrix-skill-card:hover {
        background: rgba(255, 68, 0, 0.04);
    }

    .ms-focus-btn {
        appearance: none;
        background: transparent;
        border: none;
        padding: 0;
        text-align: left;
        display: grid;
        grid-template-columns: 26px 128px minmax(140px, 1fr);
        gap: 0.65rem;
        align-items: center;
        cursor: pointer;
        color: inherit;
        flex: 1 1 320px;
    }

    .ms-focus-btn:hover .ms-name {
        color: var(--accent, #ff4400);
    }

    .ms-icon {
        font-size: 1.1rem;
        color: var(--accent, #ff4400);
    }

    .ms-name {
        font-weight: 600;
        color: var(--text-primary);
        font-size: 0.88rem;
        transition: color 0.15s;
    }

    .ms-role {
        font-size: 0.78rem;
        color: var(--text-secondary);
    }

    .ms-proof-links {
        display: flex;
        flex-wrap: wrap;
        gap: 0.35rem;
        justify-content: flex-end;
        flex: 1 1 260px;
    }

    .ms-proof-link {
        appearance: none;
        cursor: pointer;
        display: inline-flex;
        align-items: center;
        gap: 0.25rem;
        padding: 0.22rem 0.52rem;
        font-size: 0.68rem;
        font-weight: 600;
        text-decoration: none;
        border: 1px solid rgba(255, 68, 0, 0.38);
        background: rgba(255, 68, 0, 0.08);
        color: var(--accent, #ff4400);
        transition: background 0.15s, color 0.15s;
    }

    .ms-proof-link:hover {
        background: var(--accent, #ff4400);
        color: #000;
    }

    .ms-proof-link.cert {
        border-color: rgba(52, 211, 153, 0.38);
        background: rgba(52, 211, 153, 0.08);
        color: #34d399;
    }

    .ms-proof-link.cert:hover {
        background: #34d399;
        color: #000;
    }

    /* ── Light Mode ── */
    :global(body.light-mode) .sk-toolbar {
        border-bottom-color: rgba(0, 0, 0, 0.12);
    }
    :global(body.light-mode) .sk-switch,
    :global(body.light-mode) .mf-pill {
        border-color: rgba(0, 0, 0, 0.22);
    }
    :global(body.light-mode) .sk-switch-btn:not(.active),
    :global(body.light-mode) .mf-pill:not([aria-pressed="true"]) {
        color: #3f3f46;
    }
    :global(body.light-mode) .sk-switch-btn.active {
        background: #b33600;
        color: #ffffff;
    }
    :global(body.light-mode) .mf-pill[aria-pressed="true"] {
        border-color: #b33600;
        color: #b33600;
        background: #ffffff;
    }
    :global(body.light-mode) .topo-board,
    :global(body.light-mode) .sk-inspector,
    :global(body.light-mode) .problem-card,
    :global(body.light-mode) .matrix-items {
        background: rgba(245, 245, 240, 0.96);
        border-color: rgba(0, 0, 0, 0.18);
    }
    :global(body.light-mode) .wire-line {
        stroke: rgba(0, 0, 0, 0.16);
    }
    :global(body.light-mode) .wire-line.active {
        stroke: #d94100;
    }
    :global(body.light-mode) .topo-layer,
    :global(body.light-mode) .insp-head,
    :global(body.light-mode) .matrix-skill-card {
        border-color: rgba(0, 0, 0, 0.12);
    }
    :global(body.light-mode) .sk-node {
        background: #ffffff;
        border-color: rgba(0, 0, 0, 0.22);
        color: #18181b;
    }
    :global(body.light-mode) .sk-node-proof {
        color: #3f3f46;
        border-left-color: rgba(0, 0, 0, 0.18);
    }
    :global(body.light-mode) .sk-node.selected {
        background: rgba(217, 65, 0, 0.12);
        border-color: #b33600;
        box-shadow: 3px 3px 0 #b33600;
        color: #111;
    }
    :global(body.light-mode) .sk-node.selected .sk-node-proof {
        color: #18181b;
    }
    :global(body.light-mode) .insp-adr {
        background: rgba(0, 0, 0, 0.04);
    }
    :global(body.light-mode) .insp-proj-btn,
    :global(body.light-mode) .ms-proof-link,
    :global(body.light-mode) .problem-open-proj {
        background: #ffffff;
        color: #b33600;
        border-color: rgba(179, 54, 0, 0.55);
    }
    :global(body.light-mode) .insp-proj-btn:hover,
    :global(body.light-mode) .ms-proof-link:hover,
    :global(body.light-mode) .problem-open-proj:hover {
        background: #b33600;
        border-color: #b33600;
        color: #ffffff;
    }
    :global(body.light-mode) .insp-neighbor-btn,
    :global(body.light-mode) .insp-repo-link,
    :global(body.light-mode) .problem-tech-chip {
        border-color: rgba(0, 0, 0, 0.26);
        background: #ffffff;
        color: #1f2937;
    }
    :global(body.light-mode) .insp-neighbor-btn:hover,
    :global(body.light-mode) .insp-repo-link:hover,
    :global(body.light-mode) .problem-tech-chip:hover {
        border-color: #b33600;
        color: #b33600;
        background: rgba(217, 65, 0, 0.06);
    }
    :global(body.light-mode) .insp-cert-btn,
    :global(body.light-mode) .ms-proof-link.cert {
        background: #ffffff;
        color: #065f46;
        border-color: rgba(6, 95, 70, 0.45);
    }
    :global(body.light-mode) .insp-cert-btn:hover,
    :global(body.light-mode) .ms-proof-link.cert:hover {
        background: #047857;
        border-color: #047857;
        color: #ffffff;
    }
    :global(body.light-mode) .problem-metric {
        color: #065f46;
        border-color: rgba(6, 95, 70, 0.35);
    }

    @media (max-width: 960px) {
        .sk-workspace {
            grid-template-columns: 1fr;
        }
        .matrix-problems {
            grid-template-columns: 1fr;
        }
    }

    @media (max-width: 640px) {
        .topo-layer {
            grid-template-columns: 1fr;
            gap: 0.45rem;
        }
        .topo-wires {
            display: none;
        }
        .ms-focus-btn {
            grid-template-columns: 24px 105px 1fr;
        }
        .ms-proof-links {
            justify-content: flex-start;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .wire-line.active {
            animation: none;
        }
        .sk-node,
        .wire-line {
            transition: none;
        }
    }
</style>
