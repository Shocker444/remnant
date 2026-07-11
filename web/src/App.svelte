<script lang="ts">
    import Router, { push } from 'svelte-spa-router';
    import { wrap } from 'svelte-spa-router/wrap';
    import Landing from './Landing.svelte';
    import Login from './Login.svelte';
    import Dashboard from './Dashboard.svelte';

    const routes = {
        '/': wrap({
            component: Landing,
            props: { onNavigate: (view: string) => push(`/${view}`) }
        }),
        '/login': wrap({
            component: Login,
            props: { onNavigate: (view: string) => push(`/${view}`) }
        }),
        '/app': Dashboard
    };
</script>

<Router {routes} />
