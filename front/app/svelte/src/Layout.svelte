<script>
    import { onMount } from "svelte";
    import Loading from "./Loading.svelte";
    import { activeLayout } from "./ui/tabStore.js";

    export const layoutHeight = "90vh";
    /**
     * @typedef {Object} Props
     * @property {string} [sidebarWidth]
     * @property {any} [tabList]
     * @property {any} [defaultTab]
     * @property {any} [topOffsetElement]
     * @property {import('svelte').Snippet} [sidebar]
     * @property {import('svelte').Snippet} [tabs]
     * @property {import('svelte').Snippet} [content]
     */

    /** @type {Props} */
    let {
        sidebarWidth = "25",
        tabList = {},
        defaultTab = Object.keys(tabList).at(0) ?? "all",
        topOffsetElement = null,
        sidebar,
        tabs,
        content
    } = $props();

    function updateTopOffset(element = null) {
        if (!element) {
            element = document.getElementById("navbar");
        }
        document.documentElement.style.setProperty("--top-offset", `${element.offsetHeight}px`);
    }
    // svelte-ignore state_referenced_locally
    updateTopOffset(topOffsetElement);
    onMount(() => {
        activeLayout.init(defaultTab);
        window.addEventListener("popstate", () => activeLayout.init());
        return () => window.removeEventListener("popstate", () => activeLayout.init());
    });
</script>

<Loading/>

<div class="layout" style="min-height: {layoutHeight};">
    <aside class="sidebar" style="width: {sidebarWidth}%; min-height: {layoutHeight};">
        {@render sidebar?.()}
    </aside>

    <main class="main-content" style="width: {100-sidebarWidth}%; min-height: {layoutHeight};">
        <nav id="tabs" class="tabs-bar">
            {#if tabs}
                {@render tabs?.()}
            {:else if Object.keys(tabList).length}
                <div class="tabs">
                    <ul>
                        {#each Object.entries(tabList) as [tabRef, tabTitle]}
                            <li class:is-active={$activeLayout === tabRef}>
                                <a onclick={() => activeLayout.change(tabRef)} href="{null}">{tabTitle}</a>
                            </li>
                        {/each}
                    </ul>
                </div>
            {/if}
        </nav>

        <div class="content-area pl-5">
            {@render content?.()}
        </div>
    </main>
</div>

<style>
    .layout {
        display: flex;
        width: 100vw;
    }

    .sidebar {
        flex-shrink: 0;
        border-right: 1px solid var(--bulma-border-weak);
        background-color: var(--bulma-scheme-main-bis);
        min-width: 250px;
        max-width: 400px;
        z-index: 2;
    }

    .main-content {
        flex: 1;
        display: flex;
        flex-direction: column;
        min-height: 0;
    }

    .content-area {
        flex: 1;
        padding: 2% 5% 2% 1%;
        overflow: visible;
    }
</style>
