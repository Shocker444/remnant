<script lang="ts">
    import { onMount } from 'svelte';
    import heroImage from './assets/shocker_hero_v7.png';

    let { onNavigate } = $props<{ onNavigate: (view: string) => void }>();

    let scrollY = $state(0);
    let hasScrolled = $derived(scrollY > 20);

    // Testimonial rotation
    const testimonials = [
        { quote: "We cut our screening time by 60% without sacrificing quality. The conversations feel remarkably human.", name: "Sarah Chen", role: "VP of Engineering, TechCorp" },
        { quote: "Candidates actually enjoy the process. That's a first for technical interviews at our scale.", name: "Marcus Rivera", role: "Head of Talent, ScaleUp Inc." },
        { quote: "The structured evaluation removed so much bias from our pipeline. Every candidate gets the same fair shot.", name: "Priya Sharma", role: "CTO, BuildFast" },
    ];
    let activeTestimonial = $state(0);

    onMount(() => {
        const interval = setInterval(() => {
            activeTestimonial = (activeTestimonial + 1) % testimonials.length;
        }, 5000);

        return () => clearInterval(interval);
    });

    // Custom Svelte Actions for Scroll & Load Animations
    function fadeUp(node: HTMLElement, { delay = 0, duration = 1000, y = 40 } = {}) {
        node.style.opacity = '0';
        node.style.transform = `translateY(${y}px)`;
        node.style.transition = `opacity ${duration}ms cubic-bezier(0.16, 1, 0.3, 1) ${delay}ms, transform ${duration}ms cubic-bezier(0.16, 1, 0.3, 1) ${delay}ms`;
        node.style.willChange = 'opacity, transform';

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    requestAnimationFrame(() => {
                        requestAnimationFrame(() => {
                            node.style.opacity = '1';
                            node.style.transform = 'translateY(0)';
                        });
                    });
                    observer.unobserve(node);
                }
            });
        }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });

        observer.observe(node);
        return { destroy() { observer.disconnect(); } };
    }

    function scalePop(node: HTMLElement, { delay = 0, duration = 1200 } = {}) {
        node.style.opacity = '0';
        node.style.transform = 'scale(0.95) translateY(10px)';
        node.style.transition = `opacity ${duration}ms cubic-bezier(0.16, 1, 0.3, 1) ${delay}ms, transform ${duration}ms cubic-bezier(0.16, 1, 0.3, 1) ${delay}ms`;
        node.style.willChange = 'opacity, transform';

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    requestAnimationFrame(() => {
                        requestAnimationFrame(() => {
                            node.style.opacity = '1';
                            node.style.transform = 'scale(1) translateY(0)';
                        });
                    });
                    observer.unobserve(node);
                }
            });
        }, { threshold: 0.1 });

        observer.observe(node);
        return { destroy() { observer.disconnect(); } };
    }

    const steps = [
        { num: '01', title: 'Paste your Job Description', desc: 'Drop in the role requirements. Shocker extracts the must-haves, nice-to-haves, and technical criteria automatically.' },
        { num: '02', title: 'Upload a Resume', desc: 'Attach the candidate\'s CV. The system maps their experience against the role in real-time.' },
        { num: '03', title: 'Start the Interview', desc: 'Hit go. Shocker runs a structured, conversational technical interview — complete with follow-ups and probing questions.' },
        { num: '04', title: 'Get a Scored Report', desc: 'When time\'s up, receive a detailed evaluation: skill matches, qualitative notes, and a hire recommendation.' },
    ];
</script>

<svelte:window bind:scrollY />

<!-- Removed top-level Svelte transition which was suppressing child animations -->
<div class="min-h-screen bg-white text-[#1a1a1a] flex flex-col relative overflow-x-hidden font-sans">
    
    <!-- Background Blob (Optimized) -->
    <div class="absolute top-[-20%] left-[10%] w-[80%] h-[120%] -z-10 opacity-70 pointer-events-none" style="background: radial-gradient(circle, #e0f2f1 0%, transparent 70%);" aria-hidden="true"></div>

    <!-- ──────────────────── Navigation ──────────────────── -->
    <nav class="fixed top-0 left-0 w-full z-50 transition-all duration-300 {hasScrolled ? 'bg-white/80 backdrop-blur-md shadow-sm' : 'bg-transparent'}">
        <div class="max-w-[1200px] mx-auto px-6 h-20 flex justify-between items-center">
            <!-- Left Logo -->
            <button onclick={() => window.scrollTo({ top: 0, behavior: 'smooth' })} class="flex items-center gap-2.5 bg-transparent border-none cursor-pointer p-0 group">
                <div class="w-8 h-8 rounded-[10px] bg-[#0b7569] flex items-center justify-center group-hover:bg-[#086358] transition-colors">
                    <div class="w-2.5 h-2.5 bg-white rounded-full"></div>
                </div>
                <span class="text-2xl font-bold tracking-tight text-[#111827]">Shocker</span>
            </button>

            <!-- Center Links -->
            <div class="hidden md:flex items-center gap-8">
                <a href="#platform" class="text-sm font-medium text-[#4b5563] hover:text-[#111827] transition-colors no-underline">Platform</a>
                <a href="#candidates" class="text-sm font-medium text-[#4b5563] hover:text-[#111827] transition-colors no-underline">For Candidates</a>
                <a href="#pricing" class="text-sm font-medium text-[#4b5563] hover:text-[#111827] transition-colors no-underline">Pricing</a>
                <a href="#about" class="text-sm font-medium text-[#4b5563] hover:text-[#111827] transition-colors no-underline">About Us</a>
            </div>

            <!-- Right Nav -->
            <div class="flex items-center gap-4">
                <button onclick={() => onNavigate('login')} class="hidden sm:inline-flex text-sm font-medium text-[#4b5563] hover:text-[#111827] transition-colors px-2 cursor-pointer bg-transparent border-none">
                    Sign in
                </button>
                <button onclick={() => onNavigate('login')} class="text-sm font-semibold bg-[#111827] text-white px-5 py-2.5 rounded-full hover:bg-black transition-colors cursor-pointer border-none inline-flex items-center">
                    Get Started
                </button>
            </div>
        </div>
    </nav>

    <!-- ──────────────────── Hero Section ──────────────────── -->
    <section class="w-full max-w-[1200px] mx-auto px-6 pt-28 md:pt-32 pb-20 md:pb-32 min-h-screen flex items-center">
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-12 lg:gap-8 items-center w-full -mt-10 lg:-mt-12">
            <!-- Left: Copy -->
            <div class="flex flex-col items-start pr-0 lg:pr-8" use:fadeUp={{ delay: 200 }}>
                <!-- Eyebrow Pill -->
                <!-- <div class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/60 border border-[#0b7569]/10 text-xs font-semibold text-[#0b7569] mb-8 shadow-sm backdrop-blur-sm">
                    <span class="w-2 h-2 rounded-full bg-[#0b7569]"></span>
                    Now interviewing for 500+ forward-thinking teams
                </div> -->

                <h1 class="text-[3rem] md:text-[4rem] lg:text-[4.5rem] font-bold leading-[1.05] tracking-tight text-[#111827] mb-6">
                    The interviewer <br/> that <span class="text-[#0b7569] italic font-serif font-medium tracking-normal">actually <br/> listens.</span>
                </h1>

                <p class="text-lg text-[#4b5563] font-normal leading-relaxed max-w-[480px] mb-10">
                    Conduct deep, conversational interviews at scale. Shocker feels like talking to your most empathetic recruiter—curious, unbiased, and relentlessly focused on finding true potential.
                </p>

                <!-- CTAs -->
                <div class="flex flex-col sm:flex-row items-center gap-4 w-full sm:w-auto mb-10">
                    <button onclick={() => onNavigate('app')} class="w-full sm:w-auto inline-flex items-center justify-center gap-2.5 px-8 py-3.5 bg-[#111827] text-white font-semibold rounded-full hover:bg-black transition-all group border-none cursor-pointer text-sm">
                        Start Interviewing
                        <svg class="w-4 h-4 group-hover:translate-x-1 transition-transform" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M17 8l4 4m0 0l-4 4m4-4H3"/></svg>
                    </button>
                    <button class="w-full sm:w-auto inline-flex items-center justify-center gap-2.5 px-8 py-3.5 bg-white text-[#111827] font-semibold rounded-full hover:bg-gray-50 transition-all border border-gray-200 shadow-sm cursor-pointer text-sm">
                        <div class="w-5 h-5 rounded-full bg-[#e0f2f1] flex items-center justify-center">
                            <svg class="w-2.5 h-2.5 text-[#0b7569] ml-0.5" fill="currentColor" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>
                        </div>
                        Watch Demo
                    </button>
                </div>

                <!-- Social Proof -->
                <div class="flex items-center gap-4">
                    <div class="flex -space-x-3">
                        <img class="w-8 h-8 rounded-full border-2 border-white object-cover" src="https://i.pravatar.cc/100?img=33" alt="Avatar 1">
                        <img class="w-8 h-8 rounded-full border-2 border-white object-cover" src="https://i.pravatar.cc/100?img=47" alt="Avatar 2">
                        <img class="w-8 h-8 rounded-full border-2 border-white object-cover" src="https://i.pravatar.cc/100?img=12" alt="Avatar 3">
                        <img class="w-8 h-8 rounded-full border-2 border-white object-cover" src="https://i.pravatar.cc/100?img=11" alt="Avatar 4">
                    </div>
                    <span class="text-sm font-medium text-gray-500">Loved by <strong class="text-gray-800">100k+</strong> candidates</span>
                </div>
            </div>

            <!-- Right: Image with Floating Elements -->
            <div class="relative w-full max-w-[650px] h-[550px] lg:h-[650px] mx-auto flex items-center justify-center mt-10 lg:mt-0" use:scalePop={{ delay: 400, duration: 1200 }}>
                <!-- Main Image -->
                <div class="w-full h-auto p-2 lg:p-4">
                    <img src={heroImage} alt="Shocker AI Interviewer" class="w-full h-auto object-contain rounded-[2rem] shadow-[0_20px_50px_-12px_rgba(0,0,0,0.15)] hero-image-anim" />
                </div>

                <!-- Floating Element 1 (Top Right) -->
                <div class="absolute top-10 right-0 lg:-right-8 z-10" use:fadeUp={{ delay: 800 }}>
                    <div class="bg-white/95 backdrop-blur-sm shadow-xl rounded-2xl px-4 py-3 flex items-center gap-3 float-animation">
                        <div class="flex items-end gap-1 h-3.5">
                            <div class="wave-bar"></div>
                            <div class="wave-bar"></div>
                            <div class="wave-bar"></div>
                            <div class="wave-bar"></div>
                            <div class="wave-bar"></div>
                        </div>
                        <span class="text-[13px] font-semibold text-gray-800">Listening naturally...</span>
                    </div>
                </div>

                <!-- Floating Element 2 (Bottom Left) -->
                <div class="absolute bottom-8 left-0 lg:-left-12 z-10" use:fadeUp={{ delay: 1200 }}>
                    <div class="bg-white/95 backdrop-blur-sm shadow-[0_10px_40px_-10px_rgba(0,0,0,0.15)] rounded-2xl p-4 max-w-[280px] lg:max-w-[320px] float-animation-reverse">
                        <div class="flex items-start gap-3">
                            <div class="w-7 h-7 shrink-0 rounded-full bg-[#e0f2f1] flex items-center justify-center mt-0.5">
                                <div class="w-2 h-2 bg-[#0b7569] rounded-full"></div>
                            </div>
                            <div>
                                <span class="text-xs font-bold text-gray-900 mb-1 block">Shocker</span>
                                <p class="text-[13px] text-gray-600 leading-relaxed font-medium">That's a fascinating approach to the caching problem. Could you walk me through how you handled the invalidation edge cases?</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- ──────────────────── How It Works ──────────────────── -->
    <section id="features" class="w-full bg-[#111827] text-white py-24 md:py-32">
        <div class="max-w-[1200px] mx-auto px-6">
            <div class="max-w-xl mb-16 md:mb-20" use:fadeUp={{ delay: 100 }}>
                <span class="text-xs font-bold uppercase tracking-[0.2em] text-[#0b7569] mb-4 block">How it works</span>
                <h2 class="text-3xl md:text-[2.75rem] font-bold tracking-tight leading-tight">Four steps from job description to hire decision.</h2>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-x-16 gap-y-12 md:gap-y-16">
                {#each steps as step, i}
                    <div class="flex gap-6 group" use:fadeUp={{ delay: 200 + (i * 150) }}>
                        <span class="text-5xl md:text-6xl font-extrabold text-white/[0.06] leading-none tracking-tighter group-hover:text-[#0b7569]/30 transition-colors shrink-0 select-none">{step.num}</span>
                        <div class="flex flex-col gap-3 pt-2">
                            <h3 class="text-xl font-bold text-white tracking-tight">{step.title}</h3>
                            <p class="text-white/60 leading-relaxed font-normal">{step.desc}</p>
                        </div>
                    </div>
                {/each}
            </div>
        </div>
    </section>

    <!-- ──────────────────── Features Bento Grid ──────────────────── -->
    <section class="w-full py-24 md:py-32 bg-[#faf9f7]">
        <div class="max-w-[1200px] mx-auto px-6">
            <div class="max-w-xl mb-16" use:fadeUp={{ delay: 100 }}>
                <span class="text-xs font-bold uppercase tracking-[0.2em] text-[#111827]/30 mb-4 block">Capabilities</span>
                <h2 class="text-3xl md:text-[2.75rem] font-bold tracking-tight leading-tight text-[#111827]">Everything you need to hire right.</h2>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                <!-- Card 1: Voice (large) -->
                <div class="md:col-span-2 bg-[#111827] rounded-[2rem] p-10 md:p-12 flex flex-col justify-between min-h-[280px] group relative overflow-hidden" use:fadeUp={{ delay: 200 }}>
                    <div class="absolute top-0 right-0 w-64 h-64 -translate-y-1/2 translate-x-1/2 pointer-events-none" style="background: radial-gradient(circle, rgba(11, 117, 105, 0.2) 0%, transparent 70%);"></div>
                    <div class="relative z-10">
                        <div class="w-12 h-12 rounded-2xl bg-[#0b7569]/20 flex items-center justify-center mb-6">
                            <svg class="w-6 h-6 text-[#0b7569]" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5"><path stroke-linecap="round" stroke-linejoin="round" d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z"/></svg>
                        </div>
                        <h3 class="text-2xl font-bold text-white mb-3 tracking-tight">Real-time voice conversation</h3>
                        <p class="text-white/60 leading-relaxed max-w-md">Full-duplex streaming audio. Candidates can interrupt, pause, and think out loud — just like talking to a real person.</p>
                    </div>
                </div>

                <!-- Card 2: JD-Driven -->
                <div class="bg-white border border-gray-100 shadow-sm rounded-[2rem] p-10 flex flex-col justify-between min-h-[280px]" use:fadeUp={{ delay: 350 }}>
                    <div>
                        <div class="w-12 h-12 rounded-2xl bg-[#e0f2f1] flex items-center justify-center mb-6">
                            <svg class="w-6 h-6 text-[#0b7569]" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5"><path stroke-linecap="round" stroke-linejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/></svg>
                        </div>
                        <h3 class="text-xl font-bold text-[#111827] mb-3 tracking-tight">JD-driven context</h3>
                        <p class="text-[#4b5563] leading-relaxed">Paste a Job Description. Shocker generates targeted questions and evaluation criteria tailored to the role.</p>
                    </div>
                </div>

                <!-- Card 3: Unbiased -->
                <div class="bg-white border border-gray-100 shadow-sm rounded-[2rem] p-10 flex flex-col justify-between min-h-[260px]" use:fadeUp={{ delay: 200 }}>
                    <div>
                        <div class="w-12 h-12 rounded-2xl bg-[#e0f2f1] flex items-center justify-center mb-6">
                            <svg class="w-6 h-6 text-[#0b7569]" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5"><path stroke-linecap="round" stroke-linejoin="round" d="M3 6l3 1m0 0l-3 9a5.002 5.002 0 006.001 0M6 7l3 9M6 7l6-2m6 2l3-1m-3 1l3 9a5.002 5.002 0 006.001 0M18 7l3 9m-3-9l-6-2m0-2v2m0 16V5m0 16H9m3 0h3"/></svg>
                        </div>
                        <h3 class="text-xl font-bold text-[#111827] mb-3 tracking-tight">Unbiased & structured</h3>
                        <p class="text-[#4b5563] leading-relaxed">Every candidate gets the same rubric. Remove interviewer variance and make hiring decisions with confidence.</p>
                    </div>
                </div>

                <!-- Card 4: Instant Report (large) -->
                <div class="md:col-span-2 bg-[#111827] rounded-[2rem] p-10 md:p-12 flex flex-col justify-between min-h-[260px] relative overflow-hidden" use:fadeUp={{ delay: 350 }}>
                    <div class="absolute bottom-0 left-0 w-72 h-72 translate-y-1/2 -translate-x-1/4 pointer-events-none" style="background: radial-gradient(circle, rgba(11, 117, 105, 0.2) 0%, transparent 70%);"></div>
                    <div class="relative z-10">
                        <div class="w-12 h-12 rounded-2xl bg-[#0b7569]/20 flex items-center justify-center mb-6">
                            <svg class="w-6 h-6 text-[#0b7569]" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5"><path stroke-linecap="round" stroke-linejoin="round" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"/></svg>
                        </div>
                        <h3 class="text-2xl font-bold text-white mb-3 tracking-tight">Instant scored evaluation</h3>
                        <p class="text-white/60 leading-relaxed max-w-md">When time's up, get a complete breakdown: skill matches, qualitative notes, and a clear hire/no-hire recommendation.</p>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- ──────────────────── Testimonial ──────────────────── -->
    <section class="w-full py-24 md:py-32 bg-white border-t border-gray-100">
        <div class="max-w-[800px] mx-auto px-6 text-center" use:fadeUp={{ delay: 100 }}>
            {#key activeTestimonial}
                <div class="flex flex-col items-center gap-8 animate-fade-in">
                    <svg class="w-10 h-10 text-[#0b7569]/20" fill="currentColor" viewBox="0 0 24 24"><path d="M14.017 21v-7.391c0-5.704 3.731-9.57 8.983-10.609l.995 2.151c-2.432.917-3.995 3.638-3.995 5.849h4v10h-9.983zm-14.017 0v-7.391c0-5.704 3.748-9.57 9-10.609l.996 2.151c-2.433.917-3.996 3.638-3.996 5.849h3.983v10h-9.983z"/></svg>
                    <p class="text-2xl md:text-3xl font-bold text-[#111827] leading-snug tracking-tight max-w-[640px]">
                        "{testimonials[activeTestimonial].quote}"
                    </p>
                    <div class="flex flex-col gap-1">
                        <span class="text-sm font-bold text-[#111827]">{testimonials[activeTestimonial].name}</span>
                        <span class="text-xs text-gray-500">{testimonials[activeTestimonial].role}</span>
                    </div>
                    <!-- Dots -->
                    <div class="flex gap-2 mt-4">
                        {#each testimonials as _, i}
                            <button
                                onclick={() => activeTestimonial = i}
                                class="w-2 h-2 rounded-full transition-all duration-300 border-none cursor-pointer {i === activeTestimonial ? 'bg-[#0b7569] w-6' : 'bg-gray-200 hover:bg-gray-300'}"
                                aria-label="Testimonial {i + 1}"
                            ></button>
                        {/each}
                    </div>
                </div>
            {/key}
        </div>
    </section>

    <!-- ──────────────────── CTA Banner ──────────────────── -->
    <section class="w-full py-24 md:py-32 bg-[#faf9f7]">
        <div class="max-w-[800px] mx-auto px-6 text-center flex flex-col items-center gap-6" use:fadeUp={{ delay: 100 }}>
            <h2 class="text-4xl md:text-[3.25rem] font-bold tracking-tight text-[#111827] leading-[1.1] mb-2">
                Ready to meet your new favorite<br/>interviewer?
            </h2>
            <p class="text-lg md:text-xl text-gray-500 max-w-2xl font-normal leading-relaxed mb-4">
                Stop losing great candidates to slow processes. Let Shocker conduct thoughtful, rigorous interviews 24/7.
            </p>
            <div class="flex flex-col sm:flex-row items-center gap-4 w-full sm:w-auto">
                <button onclick={() => onNavigate('app')} class="w-full sm:w-auto inline-flex items-center justify-center gap-2.5 px-8 py-3.5 bg-[#0b7569] text-white font-semibold rounded-full hover:bg-[#096358] transition-all border-none cursor-pointer text-[15px]">
                    Try quick demo
                    <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5"><path stroke-linecap="round" stroke-linejoin="round" d="M17 8l4 4m0 0l-4 4m4-4H3"/></svg>
                </button>
                <button class="w-full sm:w-auto inline-flex items-center justify-center px-8 py-3.5 bg-white text-gray-700 font-semibold rounded-full hover:bg-gray-50 transition-all border border-gray-200 shadow-[0_2px_10px_rgba(0,0,0,0.02)] cursor-pointer text-[15px]">
                    Talk to Sales
                </button>
            </div>
            <p class="text-sm text-gray-400 mt-2">No credit card required. Setup takes less than 5 minutes.</p>
        </div>
    </section>

    <!-- ──────────────────── Footer ──────────────────── -->
    <footer class="w-full bg-white border-t border-gray-100 py-12">
        <div class="max-w-[1200px] mx-auto px-6 flex flex-col sm:flex-row justify-between items-center gap-6" use:fadeUp={{ delay: 100 }}>
            <!-- Left Logo -->
            <button onclick={() => window.scrollTo({ top: 0, behavior: 'smooth' })} class="flex items-center gap-2.5 bg-transparent border-none cursor-pointer p-0 group">
                <div class="w-7 h-7 rounded-[8px] bg-[#0b7569] flex items-center justify-center group-hover:bg-[#086358] transition-colors">
                    <div class="w-2 h-2 bg-white rounded-full"></div>
                </div>
                <span class="text-lg font-bold tracking-tight text-[#111827]">Shocker</span>
            </button>

            <!-- Links -->
            <div class="flex items-center gap-8">
                <a href="#privacy" class="text-[14px] text-gray-400 hover:text-gray-600 transition-colors no-underline">Privacy Policy</a>
                <a href="#terms" class="text-[14px] text-gray-400 hover:text-gray-600 transition-colors no-underline">Terms of Service</a>
                <a href="#rights" class="text-[14px] text-gray-400 hover:text-gray-600 transition-colors no-underline">Candidate Rights</a>
            </div>

            <!-- Copyright -->
            <span class="text-[14px] text-gray-400">© 2026 Shocker Agent Inc.</span>
        </div>
    </footer>
</div>

<style>
    .hero-image-anim {
        animation: hero-breathe 6s ease-in-out infinite;
        will-change: transform;
    }

    @keyframes hero-breathe {
        0%, 100% { transform: scale(1) translateY(0); }
        50% { transform: scale(1.02) translateY(-8px); }
    }

    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    .animate-fade-in {
        animation: fadeIn 0.5s ease-in-out;
    }

    .float-animation {
        animation: float 6s ease-in-out infinite;
        will-change: transform;
    }
    
    .float-animation-reverse {
        animation: float 7s ease-in-out infinite reverse;
        will-change: transform;
    }

    @keyframes float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }
    
    .wave-bar {
        width: 3px;
        background-color: #0b7569;
        border-radius: 9999px;
        animation: wave 1.2s ease-in-out infinite;
    }
    .wave-bar:nth-child(1) { height: 40%; animation-delay: 0.0s; }
    .wave-bar:nth-child(2) { height: 100%; animation-delay: 0.2s; }
    .wave-bar:nth-child(3) { height: 60%; animation-delay: 0.4s; }
    .wave-bar:nth-child(4) { height: 80%; animation-delay: 0.6s; }
    .wave-bar:nth-child(5) { height: 50%; animation-delay: 0.8s; }

    @keyframes wave {
        0%, 100% { transform: scaleY(0.4); }
        50% { transform: scaleY(1); }
    }
</style>
