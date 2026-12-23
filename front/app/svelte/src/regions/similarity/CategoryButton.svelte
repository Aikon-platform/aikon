<script>
    import { categoryInfo } from "./similarityCategory.js";
    import {i18n} from "../../utils.svelte.js";

    /**
     * @typedef {Object} Props
     * @property {boolean} [selectable]
     * @property {boolean} [isSelected]
     * @property {any} category
     * @property {any} [toggle]
     * @property {string} [padding]
     */

    /** @type {Props} */
    let {
        selectable = true,
        isSelected = false,
        category,
        toggle = () => {},
        padding = "px-2"
    } = $props();

    const categoryTitle = $derived(categoryInfo[category].title);

    const t = $derived({
        categorize: {en: `Categorize as “${categoryTitle}”`, fr: `Catégoriser comme « ${categoryTitle} »`},
        uncategorize: {en: `Remove “${categoryTitle}” category`, fr: `Retirer la catégorie « ${categoryTitle} »`},
    });

    const catTitle = () => {
        if (!selectable) return categoryTitle
        return isSelected ? i18n("uncategorize", t) : i18n("categorize", t);
    }
</script>

<span class="tag py-4 {padding} {selectable ? 'is-hoverable' : ''}" class:is-selected={isSelected} role="button" tabindex="0"
      onclick={() => toggle(category)} onkeyup={null} title={catTitle()}>
    {@html categoryInfo[category].svg}
</span>
