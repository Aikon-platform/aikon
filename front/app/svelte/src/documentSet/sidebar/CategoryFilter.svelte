<script>
    import CategoryButton from "../../regions/similarity/CategoryButton.svelte";



    /**
     * @typedef {Object} Props
     * @property {any} categories
     * @property {any} [counts] - {category: nb of pairs}
     * @property {Set<number>} selected
     * @property {any} toggle
     * @property {boolean} [disabled]
     */

    /** @type {Props} */
    let {
        categories,
        counts = {},
        selected,
        toggle,
        disabled = false
    } = $props();
</script>

<div class="level is-mobile mb-0" class:is-disabled={disabled}>
    {#each categories as cat}
        <div class="level-item has-text-centered">
            <div>
                <CategoryButton category={cat} isSelected={selected.has(cat)} selectable={!disabled}
                                toggle={c => disabled || toggle(c)}/>
                <p class="is-size-7 mt-1">{counts[cat] || 0}</p>
            </div>
        </div>
    {/each}
</div>
