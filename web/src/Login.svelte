<script lang="ts">
    import { fade, fly } from 'svelte/transition';
    import { push } from 'svelte-spa-router';
    
    let isSignUp = $state(false);
    let email = $state('');
    let password = $state('');
    let firstName = $state('');
    let lastName = $state('');
    let isLoading = $state(false);
    let errorMsg = $state('');

    const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

    const handleAuth = async () => {
        isLoading = true;
        errorMsg = '';
        try {
            // For now, the backend /auth endpoint handles both login and creation.
            // If we have first/last name, we could theoretically send them, but the 
            // current backend schema only expects email/password.
            const response = await fetch(`${API_URL}/auth`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ email: email, password: password })
            });

            if (!response.ok) {
                const errData = await response.json().catch(() => ({}));
                throw new Error(errData.detail || "Authentication failed");
            }
            push('/app');
        } catch (err: any) {
            errorMsg = err.message || "An error occurred during authentication";
        } finally {
            isLoading = false;
        }
    };
</script>

<div class="min-h-screen bg-[#050505] flex items-center justify-center p-4 relative overflow-hidden font-sans" in:fade={{ duration: 400 }} out:fade={{ duration: 300 }}>
    <!-- Geometric Background Shapes -->
    <div class="absolute inset-0 pointer-events-none z-0 overflow-hidden">
        <div class="absolute top-0 right-0 w-[50vw] h-[100vh] bg-[#00d084] skew-x-[-15deg] translate-x-[20%]"></div>
        <div class="absolute top-[20%] right-[-5%] w-[40vw] h-[80vh] bg-[#2a30b0] skew-x-[-15deg] translate-x-[20%]"></div>
        <div class="absolute bottom-[-10%] right-[-10%] w-[50vw] h-[50vh] bg-[#97d85e] rounded-tl-full"></div>
    </div>

    <!-- Main Card -->
    <div 
        class="relative z-10 w-full max-w-[1000px] bg-white rounded-[2rem] shadow-2xl flex flex-col md:flex-row overflow-hidden min-h-[600px]"
        in:fly={{ y: 30, duration: 800, delay: 100 }}
    >
        <!-- Left Column: Form -->
        <div class="w-full md:w-[55%] bg-[#fdfaf5] p-10 md:p-14 flex flex-col">
            <button onclick={() => push('/')} class="self-start text-gray-500 hover:text-gray-900 transition-colors flex items-center gap-2 text-sm font-medium bg-transparent border-none cursor-pointer mb-8 p-0">
                <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                </svg>
                Back to Home
            </button>

            <h2 class="text-3xl font-bold text-[#111827] tracking-tight mb-2">
                {isSignUp ? 'Create your account' : 'Welcome back'}
            </h2>
            <p class="text-gray-600 text-sm mb-8">
                {isSignUp ? 'Choose an account option that works best for you.' : 'Enter your credentials to access your dashboard.'}
            </p>

            <!-- Custom Toggle -->
            <div class="bg-[#e9e4dc] p-1 rounded-full flex mb-6 relative">
                <div 
                    class="absolute top-1 bottom-1 w-[calc(50%-4px)] bg-[#00e5a3] rounded-full shadow-sm transition-transform duration-300 ease-in-out"
                    style="transform: translateX({isSignUp ? 'calc(100% + 8px)' : '0'})"
                ></div>
                <button 
                    type="button"
                    onclick={() => isSignUp = false} 
                    class="flex-1 py-2.5 text-sm font-bold z-10 rounded-full transition-colors {!isSignUp ? 'text-white' : 'text-gray-600 hover:text-gray-900'}"
                >
                    Sign In
                </button>
                <button 
                    type="button"
                    onclick={() => isSignUp = true} 
                    class="flex-1 py-2.5 text-sm font-bold z-10 rounded-full transition-colors {isSignUp ? 'text-white' : 'text-gray-600 hover:text-gray-900'}"
                >
                    Sign Up
                </button>
            </div>

            <p class="text-xs text-gray-500 text-center mb-8 flex items-center justify-center gap-2">
                <svg class="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"/></svg>
                {isSignUp ? 'Full-featured account for teams' : 'Secure access to your interviews'}
            </p>

            <form onsubmit={(e) => { e.preventDefault(); handleAuth(); }} class="flex flex-col gap-4 flex-1">
                {#if isSignUp}
                    <div class="flex gap-4" in:fade={{duration: 200}}>
                        <div class="flex-1">
                            <label for="firstName" class="block text-sm font-medium text-gray-700 mb-1.5">First name</label>
                            <input type="text" id="firstName" bind:value={firstName} class="w-full bg-[#f0ebd9] border border-transparent rounded-lg px-4 py-3 text-gray-900 placeholder-gray-400 focus:outline-none focus:bg-white focus:border-[#00e5a3] focus:ring-1 focus:ring-[#00e5a3] transition-all text-sm font-medium" required={isSignUp} />
                        </div>
                        <div class="flex-1">
                            <label for="lastName" class="block text-sm font-medium text-gray-700 mb-1.5">Last name</label>
                            <input type="text" id="lastName" bind:value={lastName} class="w-full bg-[#f0ebd9] border border-transparent rounded-lg px-4 py-3 text-gray-900 placeholder-gray-400 focus:outline-none focus:bg-white focus:border-[#00e5a3] focus:ring-1 focus:ring-[#00e5a3] transition-all text-sm font-medium" required={isSignUp} />
                        </div>
                    </div>
                {/if}

                <div>
                    <label for="email" class="block text-sm font-medium text-gray-700 mb-1.5">Email address</label>
                    <input type="email" id="email" bind:value={email} class="w-full bg-[#f0ebd9] border border-transparent rounded-lg px-4 py-3 text-gray-900 placeholder-gray-400 focus:outline-none focus:bg-white focus:border-[#00e5a3] focus:ring-1 focus:ring-[#00e5a3] transition-all text-sm font-medium" required />
                </div>

                <div>
                    <div class="flex justify-between items-center mb-1.5">
                        <label for="password" class="block text-sm font-medium text-gray-700">Password</label>
                        {#if !isSignUp}
                            <button type="button" class="text-xs font-semibold text-[#00d084] hover:text-[#00ab6c] transition-colors bg-transparent border-none p-0 cursor-pointer">Forgot?</button>
                        {/if}
                    </div>
                    <input type="password" id="password" bind:value={password} class="w-full bg-[#f0ebd9] border border-transparent rounded-lg px-4 py-3 text-gray-900 placeholder-gray-400 focus:outline-none focus:bg-white focus:border-[#00e5a3] focus:ring-1 focus:ring-[#00e5a3] transition-all text-sm font-medium" required />
                </div>

                {#if isSignUp}
                    <div class="mt-2 flex flex-col gap-2" in:fade={{duration: 200}}>
                        <label class="flex items-start gap-2 cursor-pointer">
                            <input type="checkbox" class="mt-1 accent-[#00e5a3]" required />
                            <span class="text-xs text-gray-600">I agree to Remnant's <a href="#/" class="text-[#2a30b0] hover:underline">Terms & Conditions</a> and <a href="#/" class="text-[#2a30b0] hover:underline">Privacy Policy</a>.</span>
                        </label>
                    </div>
                {/if}

                {#if errorMsg}
                    <div class="text-red-500 bg-red-50 rounded-lg p-3 text-xs font-semibold text-center mt-2 border border-red-100">{errorMsg}</div>
                {/if}

                <div class="mt-auto pt-8">
                    <button type="submit" disabled={isLoading} class="w-full bg-[#111827] text-white font-semibold py-3.5 rounded-lg hover:bg-black transition-colors flex justify-center items-center gap-2 disabled:opacity-70 disabled:cursor-not-allowed text-sm shadow-md border-none cursor-pointer">
                        {#if isLoading}
                            <svg class="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg>
                        {:else}
                            {isSignUp ? 'Create Account' : 'Sign In'}
                        {/if}
                    </button>
                </div>
            </form>
        </div>

        <!-- Right Column: Features -->
        <div class="w-full md:w-[45%] bg-white p-10 md:p-14 flex flex-col justify-center border-l border-gray-100">
            <div class="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center mb-6">
                <svg class="w-6 h-6 text-[#111827]" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"/></svg>
            </div>
            
            <h3 class="text-3xl font-bold text-[#111827] tracking-tight mb-4 leading-tight">
                Power Up Your<br/>Interviews
            </h3>
            <p class="text-sm text-gray-600 mb-8 leading-relaxed">
                Everything you need to conduct, evaluate, and scale your technical interviews securely and efficiently.
            </p>

            <ul class="flex flex-col gap-5 mb-12">
                <li class="flex items-center gap-3">
                    <svg class="w-5 h-5 text-[#00d084] flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"/></svg>
                    <span class="text-gray-800 text-sm font-medium">Ultra-realistic AI agents</span>
                </li>
                <li class="flex items-center gap-3">
                    <svg class="w-5 h-5 text-[#00d084] flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"/></svg>
                    <span class="text-gray-800 text-sm font-medium">Instant candidate evaluation</span>
                </li>
                <li class="flex items-center gap-3">
                    <svg class="w-5 h-5 text-[#00d084] flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"/></svg>
                    <span class="text-gray-800 text-sm font-medium">Enterprise security features</span>
                </li>
            </ul>

            <hr class="border-gray-100 mb-8" />

            <div>
                <p class="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-6">Trusted By Market Leaders</p>
                <div class="flex items-center gap-6 opacity-60 grayscale hover:grayscale-0 transition-all">
                    <!-- Placeholder Logos -->
                    <svg class="h-6" viewBox="0 0 100 30" fill="currentColor"><text x="0" y="20" font-family="Arial" font-weight="bold" font-size="20">OpenAI</text></svg>
                    <svg class="h-6" viewBox="0 0 100 30" fill="currentColor"><text x="0" y="20" font-family="Arial" font-weight="bold" font-size="22">IBM</text></svg>
                    <svg class="h-6" viewBox="0 0 100 30" fill="currentColor"><text x="0" y="20" font-family="Arial" font-weight="bold" font-size="20" letter-spacing="2">CISCO</text></svg>
                </div>
            </div>
        </div>
    </div>
</div>
