import avatar from "$lib/assets/avatar.webp";

// Portfolio Data
export const portfolioData = {
    profile: {
        name: "Pranav Agarkar",
    role: "Fullstack Developer",
    tagline:
        "B.Tech CSE student building production-grade systems: P2P networking tools, encrypted APIs, and ML-powered dashboards. Seeking internships & early-career SDE roles.",
    location: "Solapur, India",
    status: "Seeking Internships & SDE Roles",
    socials: [
      {
        name: "GitHub",
        url: "https://github.com/PranavAgarkar07",
        label: "GH REPO",
        icon: "github",
      },
      {
        name: "LinkedIn",
        url: "https://www.linkedin.com/in/pranavagarkar",
        label: "LinkedIn",
        icon: "linkedin",
      },
      {
        name: "Email",
        url: "mailto:pranavagarkar8@gmail.com",
        label: "MAIL TO",
        icon: "envelope",
      },
      {
        name: "Resume",
        url: "/Pranav_Agarkar_Resume.pdf",
        label: "RESUME",
        icon: "file",
      },
    ],
    avatar: avatar, // Asset path
  },
  about: {
    bio: "3rd Year B.Tech CSE student at Walchand Institute of Technology, Solapur. I build production-grade systems with Go, Django, and modern frontend frameworks. From zero-knowledge encrypted task APIs to offline P2P file transfer with AES-256-GCM and auto-discovery, I engineer secure, real-world solutions. AICTE internship in Generative AI & Agentic Systems (2026). Open to internships and early-career SDE roles across India.",
    stats: [
      { label: "GRADUATION", value: "May 2028" },
      { label: "FOCUS", value: "Systems + Web" },
      { label: "LOCATION", value: "Solapur / Remote" },
    ],
  },
  skills: [
    {
      category: "Languages",
      items: [
        {
          name: "Python",
          icon: "devicon-python-plain colored",
          level: "Expert",
          projects: ["TaskVault Lite", "KisanRakshak", "namolead", "golden-hour-ai", "customer_service_env"],
          certificates: ["Python Programming (AD141 · RHA v9.0)", "Explore Machine Learning using Python", "MongoDB Python Developer Path"],
        },
        {
          name: "Go",
          icon: "devicon-go-original-wordmark colored",
          level: "Proficient",
          projects: ["BeamSync", "KisanRakshak"],
        },
        {
          name: "TypeScript",
          icon: "devicon-typescript-plain colored",
          level: "Proficient",
          projects: ["KisanRakshak", "Portfolio", "VidyaSetu", "BeamSync"],
        },
        {
          name: "JavaScript",
          icon: "devicon-javascript-plain colored",
          level: "Proficient",
          projects: ["TaskVault Lite", "CommunityPulse", "web-dev-task-3", "apexplanet-task-2"],
          certificates: ["Web Development Internship (HTML, CSS, JS)", "Web Development Fundamentals (Digital Badge)"],
        },
        {
          name: "Kotlin",
          icon: "devicon-kotlin-plain colored",
          level: "Proficient",
          projects: ["BeamSync Mobile", "BookStore"],
        },
        {
          name: "Java",
          icon: "devicon-java-plain colored",
          level: "Proficient",
          projects: ["urlshortener", "AdvanceJavaProgramming"],
          certificates: ["Programming using Java"],
        },
        {
          name: "C / C++",
          icon: "devicon-cplusplus-plain colored",
          level: "Proficient",
          projects: ["90DaysDSAWithGATE", "dsa-practice"],
        },
        {
          name: "Bash",
          icon: "devicon-bash-plain colored",
          level: "Proficient",
          projects: ["BeamSync", "dotfiles"],
        },
        {
          name: "SQL",
          icon: "devicon-azuresqldatabase-plain colored",
          level: "Proficient",
          projects: ["KisanRakshak", "urlshortener", "Portfolio"],
        },
      ],
    },
    {
      category: "Backend, Cloud & Systems",
      items: [
        {
          name: "Django",
          icon: "devicon-django-plain colored",
          level: "Expert",
          projects: ["namolead", "TaskVault Lite", "KisanRakshak", "Portfolio"],
        },
        {
          name: "Django REST",
          icon: "devicon-djangorest-plain colored",
          level: "Expert",
          projects: ["TaskVault Lite", "namolead", "Portfolio"],
        },
        {
          name: "Wagtail",
          icon: "custom:wagtail",
          level: "Proficient",
          projects: ["namolead", "Portfolio"],
        },
        {
          name: "FastAPI",
          icon: "devicon-fastapi-plain colored",
          level: "Proficient",
          projects: ["customer_service_env", "golden-hour-ai"],
        },
        {
          name: "Spring MVC",
          icon: "devicon-spring-original colored",
          level: "Familiar",
          projects: ["urlshortener"],
        },
        {
          name: "Linux",
          icon: "devicon-linux-plain colored",
          level: "Expert",
          projects: ["openhuman", "dotfiles", "BeamSync"],
          certificates: ["Linux Fundamentals (RH104 · v9.1)"],
        },
        {
          name: "Docker",
          icon: "devicon-docker-plain colored",
          level: "Proficient",
          projects: ["namolead", "Portfolio", "customer_service_env"],
          certificates: ["OpenShift Containers with Podman (DO188 · v4.18)"],
        },
        {
          name: "Git",
          icon: "devicon-git-plain colored",
          level: "Proficient",
          projects: ["openhuman", "BeamSync", "VidyaSetu"],
          certificates: ["GitHub Foundations", "Introduction to Git", "GirlScript Summer of Code 2026"],
        },
        {
          name: "K8s",
          icon: "devicon-kubernetes-plain colored",
          level: "Familiar",
          certificates: ["Introduction to Kubernetes (LFS158)"],
        },
      ],
    },
    {
      category: "Frontend, Mobile & AI",
      items: [
        {
          name: "Svelte",
          icon: "devicon-svelte-plain colored",
          level: "Proficient",
          projects: ["BeamSync", "Portfolio"],
        },
        {
          name: "React",
          icon: "devicon-react-original colored",
          level: "Proficient",
          projects: ["TaskVault Lite", "KisanRakshak", "golden-hour-ai", "VidyaSetu"],
        },
        {
          name: "React Native",
          icon: "devicon-reactnative-original colored",
          level: "Proficient",
          projects: ["CommunityPulse"],
        },
        {
          name: "Next.js",
          icon: "devicon-nextjs-plain colored",
          level: "Proficient",
          projects: ["VidyaSetu"],
          certificates: ["GirlScript Summer of Code 2026"],
        },
        {
          name: "HTML5/CSS3",
          icon: "devicon-html5-plain colored",
          level: "Expert",
          projects: ["Portfolio", "wit-solapur-demo-site", "web-dev-task-3", "apexplanet-task-2"],
          certificates: ["Web Development Internship (HTML, CSS, JS)", "Web Development Fundamentals (Digital Badge)"],
        },
        {
          name: "PyTorch",
          icon: "devicon-pytorch-original colored",
          level: "Proficient",
          projects: ["customer_service_env"],
          certificates: ["Generative AI & Agentic Systems Engineering Internship"],
        },
        {
          name: "XGBoost / ML",
          icon: "devicon-scikitlearn-plain colored",
          level: "Proficient",
          projects: ["KisanRakshak", "golden-hour-ai", "data-analytics-internship"],
          certificates: ["Machine Learning Foundation Certification", "Explore Machine Learning using Python"],
        },
      ],
    },
    {
      category: "Databases & Storage",
      items: [
        {
          name: "PostgreSQL",
          icon: "devicon-postgresql-plain colored",
          level: "Proficient",
          projects: ["Portfolio", "KisanRakshak", "VidyaSetu", "golden-hour-ai"],
        },
        {
          name: "MongoDB",
          icon: "devicon-mongodb-plain colored",
          level: "Proficient",
          certificates: [
            "MongoDB Python Developer Path",
            "CRUD Operations in MongoDB (Skill Badge)",
            "MongoDB Indexing Design Fundamentals (Skill Badge)",
          ],
        },
        {
          name: "Redis",
          icon: "devicon-redis-plain colored",
          level: "Proficient",
          projects: ["golden-hour-ai"],
        },
        {
          name: "MySQL",
          icon: "devicon-mysql-plain colored",
          level: "Proficient",
          projects: ["urlshortener"],
        },
        {
          name: "Firebase",
          icon: "devicon-firebase-plain colored",
          level: "Proficient",
          projects: ["CommunityPulse"],
        },
      ],
    },
  ],
  projects: [
    {
      name: "BeamSync",
      description:
        "Offline P2P file transfer tool with zero-config auto-discovery and QR pairing. Encrypts data with AES-256-GCM (no cloud, no accounts). Built with Go and Wails. 32 GitHub stars from developers who use it for air-gapped transfers.",
      featured: true,
      seriesTag: "BeamSync Ecosystem",
      githubStars: 32,
      images: [
        {
          src: "images/beamsync/appiconStartingpage.webp",
          alt: "BeamSync app icon and starting page",
        },
        {
          src: "images/beamsync/appSS1.webp",
          alt: "BeamSync file transfer interface",
        },
        {
          src: "images/beamsync/appSS2.webp",
          alt: "BeamSync peer discovery and connection",
        },
        {
          src: "images/beamsync/appSS3.webp",
          alt: "BeamSync QR sync and mobile pairing",
        },
      ],
      tags: ["Go", "Wails", "Svelte", "Networking", "P2P"],
      isLive: true,
      links: [
        {
          label: "Website",
          url: "https://pranavagarkar07.github.io/BeamSync/",
          icon: "external-link",
        },
        {
          label: "GitHub",
          url: "https://github.com/PranavAgarkar07/BeamSync",
          icon: "github",
        },
      ],
    },
    {
      name: "TaskVault Lite",
      description:
        "Encrypted task manager with JWT/OAuth authentication and AES-128-CBC encryption, achieving 1,247 req/min throughput. Replaced manual tracking workflows with a secure API-first system. Built with Django REST Framework and React.",
      images: [
        {
          src: "images/taskvault/HomepageSS-card.webp",
          fullSrc: "images/taskvault/HomepageSS.webp",
          alt: "TaskVault Lite homepage",
        },
        {
          src: "images/taskvault/LoginPageSS-card.webp",
          fullSrc: "images/taskvault/LoginPageSS.webp",
          alt: "TaskVault Lite login page with OAuth options",
        },
        {
          src: "images/taskvault/MainDashboardSS-card.webp",
          fullSrc: "images/taskvault/MainDashboardSS.webp",
          alt: "TaskVault Lite main dashboard with task list",
        },
        {
          src: "images/taskvault/secureDBwithEncrypetedTasks-card.webp",
          fullSrc: "images/taskvault/secureDBwithEncrypetedTasks.webp",
          alt: "TaskVault Lite secure database with encrypted tasks",
        },
      ],
      tags: ["Django", "React", "JWT", "OAuth", "Security"],
      githubStars: 14,
      isLive: true,
      links: [
        {
          label: "Live Demo",
          url: "https://taskvault-lite.vercel.app/",
          icon: "external-link",
        },
        {
          label: "GitHub",
          url: "https://github.com/PranavAgarkar07/TaskVault-lite",
          icon: "github",
        },
      ],
    },
    {
      name: "KisanRakshak",
      description:
        "Predicts farmer distress risk across 10 districts using XGBoost on 6 agricultural signals. SHAP-explainable scores + real-time heatmap dashboards for early intervention. Built with React, Django, Go, and TimescaleDB.",
      githubStars: 8,
      images: [
        {
          src: "images/kisanrakshak/01-dashboard-card.webp",
          fullSrc: "images/kisanrakshak/01-dashboard.webp",
          alt: "KisanRakshak CDI heatmap dashboard showing all 10 Vidarbha districts ranked by Crop Distress Index",
        },
        {
          src: "images/kisanrakshak/02-district-detail-card.webp",
          fullSrc: "images/kisanrakshak/02-district-detail.webp",
          alt: "District detail view with SHAP waterfall chart explaining feature contributions to CDI score",
        },
        {
          src: "images/kisanrakshak/03-notifications-card.webp",
          fullSrc: "images/kisanrakshak/03-notifications.webp",
          alt: "Alert notification panel with PDF distress report generation and CDI threshold-based severity levels",
        },
        {
          src: "images/kisanrakshak/06-dashboard-full-card.webp",
          fullSrc: "images/kisanrakshak/06-dashboard-full.webp",
          alt: "Full dashboard overview with CDI trend chart, district ranking table, and alert timeline",
        },
      ],
      tags: [
        "React",
        "TypeScript",
        "Django",
        "Python",
        "Go",
        "XGBoost",
        "AI/ML",
        "TimescaleDB",
      ],
      isLive: false,
      links: [
        {
          label: "GitHub",
          url: "https://github.com/PranavAgarkar07/KisanRakshak",
          icon: "github",
        },
      ],
    },
    {
      name: "BeamSync Mobile",
      description:
        "Android companion that extends the BeamSync ecosystem to mobile: scan a QR code to pair, transfer files at LAN speed with real-time progress tracking. Built with Kotlin, Jetpack Compose, and Material Design 3.",
      seriesTag: "BeamSync Ecosystem",
      githubStars: 6,
      images: [
        {
          src: "images/beamsync-mobile/permissions-card.webp",
          fullSrc: "images/beamsync-mobile/permissions.webp",
          alt: "BeamSync Mobile permissions screen with camera and Wi-Fi status indicators",
        },
        {
          src: "images/beamsync-mobile/homescreen-card.webp",
          fullSrc: "images/beamsync-mobile/homescreen.webp",
          alt: "BeamSync Mobile home screen with Receive and Send action cards",
        },
        {
          src: "images/beamsync-mobile/uploadscreen-card.webp",
          fullSrc: "images/beamsync-mobile/uploadscreen.webp",
          alt: "BeamSync Mobile upload screen showing file selection and transfer progress",
        },
        {
          src: "images/beamsync-mobile/history-card.webp",
          fullSrc: "images/beamsync-mobile/history.webp",
          alt: "BeamSync Mobile transfer history with timestamps and status indicators",
        },
      ],
      tags: [
        "Kotlin",
        "Jetpack Compose",
        "Android",
        "Material Design 3",
        "OkHttp",
        "CameraX",
      ],
      isLive: false,
      links: [
        {
          label: "GitHub",
          url: "https://github.com/PranavAgarkar07/BeamSyncMobile",
          icon: "github",
        },
      ],
    },
  ],
};
