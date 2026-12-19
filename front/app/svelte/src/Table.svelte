<script>
    /**
     * @typedef {Object} Props
     * @property {import('svelte').Snippet} [children]
     */

    /** @type {Props} */
    let { children } = $props();
</script>

<table class="table is-fullwidth">
    <tbody>
        {@render children?.()}
    </tbody>
</table>
