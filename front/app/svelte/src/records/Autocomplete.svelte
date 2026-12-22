<script>
    import { appLang } from "../constants.js";

    /**
     * @typedef {Object} Props
     * @property {any} [items]
     * @property {any} [placeholder]
     * @property {string} [name]
     * @property {string} [id]
     */

    /** @type {Props} */
    let {
        items = [],
        placeholder = `${appLang === "en" ? "Select" : "Sélectionner"} ...`,
        name = "",
        id = "",
        onelselect
    } = $props();

    let inputValue = $state("");
    let filteredItems = $state([]);
    let isOpen = $state(false);
    let selectedIndex = $state(-1);
    let selectedItem = $state(null);

    // TODO when emptying field, reset selectedIndex + selected ID
    // TODO when clicking once on the option to select, make autocomplete list disappear


    $effect.pre(() => {
        if (inputValue.length > 0) {
            filteredItems = items.filter(item =>
                item.label.toLowerCase().includes(inputValue.toLowerCase())
            );
            isOpen = true;
        } else {
            filteredItems = [];
            isOpen = false;
            if (selectedItem) {
                selectedItem = null;
                onelselect({ id: null, label: "" });
            }
        }
    });

    function handleInput() {
        selectedIndex = -1;
    }

    function handleKeydown(event) {
        if (event.key === "ArrowDown") {
            event.preventDefault();
            selectedIndex = (selectedIndex + 1) % filteredItems.length;
        } else if (event.key === "ArrowUp") {
            event.preventDefault();
            selectedIndex = selectedIndex <= 0 ? filteredItems.length - 1 : selectedIndex - 1;
        } else if (event.key === "Enter" && selectedIndex !== -1) {
            event.preventDefault();
            selectItem(filteredItems[selectedIndex]);
        }
    }

    function selectItem(item) {
        inputValue = item.label;
        selectedItem = item;
        isOpen = false;
        onelselect(item);
    }
</script>

<div class="autocomplete">
    <input class="input is-small is-wide" {name} {id}
           bind:value={inputValue} oninput={handleInput} onkeydown={handleKeydown}
           {placeholder} autocomplete="off"/>
    {#if isOpen}
        <ul class="autocomplete-list is-wide">
            {#each filteredItems as item, index}
                <!-- svelte-ignore a11y_click_events_have_key_events -->
                <li id="{id}-option-{index}" role="option" tabindex="-1"
                    class:selected={index === selectedIndex} aria-selected={index === selectedIndex}
                    onclick={() => selectItem(item)}>
                    {item.label}
                </li>
<!--                <li class:selected={index === selectedIndex}-->
<!--                    onclick={() => selectItem(item)} onkeyup={null}>-->
<!--                    {item.label}-->
<!--                </li>-->
            {/each}
        </ul>
    {/if}
</div>

<style>
    .autocomplete {
        position: relative;
    }

    input {
        padding: 8px;
    }

    .autocomplete-list {
        text-align: left;
        position: absolute;
        max-height: 200px;
        overflow-y: auto;
        border: 1px solid var(--bulma-border);
        border-top: none;
        border-radius: 0 0 4px 4px;
        background-color: var(--bulma-background);
        z-index: 1000;
        left: -25px;
        top: 17px;
        font-size: smaller;
    }

    li {
        padding: 8px;
        cursor: pointer;
    }

    li:hover, li.selected {
        background-color: var(--selected);
    }
</style>
