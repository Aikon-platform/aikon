<!-- a svelte implementation of Choices.js.

    emits:
    - `updateValues` @type {Array<Any>}
        the array of selected values

    features:
    - single and multi-choice dropdowns,
    - pre-selected choices
    - select all / unselect all choices is possible from the dropdown
    - reset the dropdown to its start state (see in good to know)
    - buffered emitting of newly set values, to limit events to what's strictly necessary
    - prefixes, svg icons or iconify icons can be set for each option
    - specific styles
    - provides a lightDisplay option, for a more discreet view

    emits:
    - "updateValues" @type {array}

    restrictions:
    - it is synchronous (no async data fetching)
    - values in each `choicesItems` and `start` objects MUST be hashable to allow comparisons
    - it does not handle updates to props

    good to know:
    - about resetting: the ancestor must define a context with `setContext("resetTrigger")` holding a `writable` store. when the store's value changes, resetting is triggered. see `InputSlider.svelte` for more details.
    - `$state.snapshot()` MUST be used to deep-copy props and objects passed from a function to another. otherwise, it will cause VERY WEIRD SIDE EFFECTS (modifying data in the parent component that is received as a props in this component...)
    - the use of global variables/objects are reduced to a strict minimum to simplifiy the flow, but are still necessary
    - this component provides a "selectAll" props. choices.js handles this by adding all `choicesItems` one by one, which creates a lot of intermediate states on this component. to mitigate this, when `selectAll` is clicked, the emitting of events is blocked for a `ispatchLockDuration` ms. `bufferedDispatch` handles the lifecycle.
-->

<script>
    import { onMount, onDestroy, getContext } from "svelte";

    import Choices from "choices.js";
    import "choices.js/public/assets/styles/choices.css";

    import { appLang } from "../constants";
    import { createNewAndOld, equalArrayShallow } from "../utils.svelte.js";

    import TooltipGeneric from "./TooltipGeneric.svelte";
    import { makeTooltipGenericState } from './tooltipGenericState.svelte';
    /** @typedef {import("./tooltipGenericState.svelte").TooltipGenericState} TooltipGenericState */

    /////////////////////////////////////////////////////

    /** @typedef {import("../utils.svelte.js").NewAndOldType} NewAndOldType */

    /**
     * @typedef DropdownChoice
     *      structure of the "choicesItems"
     * @property {any} value
     *      a HASHABLE value (string, number...). internal data emitted to parent component
     * @property {string} label
     *      value displaye to the user
     * @property {string?} group
     *      group name for nested selects
     * @property {string?} prefix
     *      string, svg or iconify identifier prefix a dropdown item
     * @property {'text'|'iconify'|'svg'|null} prefixType
     *      - 'text': prefix will be displayed as a string literal
     *      - 'iconfify': prefix will be treated as an iconify id and the corresponding icon will be displayed
     *      - 'svg': prefix is an svg and will be rendered
     */

    /**
     * @typedef DropdownChoiceArray
     * @type {DropdownChoice[]}
     */

    /**
     * @typedef {Object} Props
     * @property {DropdownChoiceArray} choicesItems
     * @property {DropdownChoice.value[]} [start]
     * @property {Boolean} multiple
     * @property {String} [searchable]
     * @property {Boolean} [lightDisplay]
     * @property {String} [placeholder]
     * @property {String?} [title]
     * @property {Boolean} [selectAll]
     */

    /** @type {Props} */
    let {
        choicesItems,
        start = [],
        multiple,
        searchable = true,
        lightDisplay = false,
        placeholder = appLang === "fr" ? "Sélectionner une valeur" : "Select a value",
        title = undefined,
        selectAll = multiple,
        onupdatevalues
    } = $props();

    const htmlId = `input-dropdown-select-${window.crypto.randomUUID()}`;
    const counterHtmlId = `input-dropdown-counter-${window.crypto.randomUUID()}`;
    const selectAllValue = `select-all-${window.crypto.randomUUID()}`;  // the value of "(un)select all" option is an UUID to ensure that the value is not a duplicate of an other item in `choices`
    const unSelectAllValue = `unselect-all-${window.crypto.randomUUID()}`;
    const dispatchLockDuration = 250;

    const tooltipState = makeTooltipGenericState();

    /** @type {Choices} defined in `initChoices()` */
    let choicesObj;

    /** @type {NewAndOldType} */
    const newAndOldSelectedValues = createNewAndOld();
    newAndOldSelectedValues.setCompareFn(equalArrayShallow);

    /** @type {writable} the `resetTrigger` context stores a writable. we subscribe to the writable, and when its value is updated, reset the dropdown. see the documentation of `InputSlider.svelte` for more info */
    const resetTriggerContext = getContext("resetTrigger") || undefined;
    resetTriggerContext?.subscribe(() => resetInputDropdown(choicesObj, choicesItems, start, selectAll));

    /** @type {Array} array of DropdownChoiceItem.value */
    let selectedValues = $state([]);

    /** @type {Array} temprarily toggled in `useDispatchLock`. when true, will block all requests */
    let dispatchLock = $state(false);

    /////////////////////////////////////////////////////

    /** block all dispatches of `updateValues` for `dispatchLockDuration` */
    const useDispatchLock = () => {
        dispatchLock = true;
        setTimeout(() => dispatchLock = false, dispatchLockDuration);
    }

    const bufferedDispatch = (_selectedValues, _dispatchLock) => {
        if ( !_dispatchLock ) {
            newAndOldSelectedValues.set(_selectedValues);
            if ( !newAndOldSelectedValues.same()  ) {
                onupdatevalues(selectedValues);
            }
        }
    };

    const toIconify = (iconifyId) => `<span class="iconify" data-icon=${iconifyId}/>`;

    const prefixToHtml = (prefix, prefixType) =>
        prefix != null && prefixType != null && prefix.length && prefixType.length
            ? `<span class="dropdown-prefix-wrapper">${
                prefixType==="iconify" ? toIconify(prefix) : prefix
            }</span>`
            : "";

    const maybeAddSelectAll = (_choicesItems, _selectAll) =>
        _selectAll
            ? [
                {
                    value: selectAllValue,
                    label: `<b>${appLang==="fr" ? "Tout sélectionner" : "Select all"}</b>`
                }, {
                    value: unSelectAllValue,
                    label: `<b>${appLang==="fr" ? "Tout retirer" : "Remove all"}</b>`
                }, ..._choicesItems
            ]
            : _choicesItems;

    const formatChoices = (_choicesItems, _selectAll) =>
        maybeAddSelectAll(_choicesItems, _selectAll)
            .map(el => {
                el.id = `dropdown-choice-${window.crypto.randomUUID()}`;;
                el.label = `<span>
                ${prefixToHtml(el.prefix || "",  el.prefixType || "")}
                <span class="dropdown-prefix-text">${el.label}</span>
            </span>`;
                return el;
            });

    /**
     * define the original `selectedValues` and pre-process `_choicesItems` (there is no global `choicesItems` to avoid confusion with the `choicesItems` props, which MUST NOT be changed to avoid side effects)
     * @param {DropdownChoiceArray} _choicesItems
     * @param {any[]} _start
     * @param {boolean} _selectedAll
     */
    function initData(_choicesItems, _start, _selectAll) {
        _choicesItems = $state.snapshot(_choicesItems);
        _start = $state.snapshot(_start);
        // all items in _choicesItems with `selected: true` will be automatically pre-selected.
        _choicesItems = formatChoices(_choicesItems, _selectAll).map(c =>
            _start.includes(c.value)
                ? ({ ...c, selected: true })
                : ({ ...c, selected: false })
        )
        selectedValues = _start
        return _choicesItems;
    }

    /**
     * reset the Choices object
     * @param {Choices} _choicesObj
     * @param {DropdownChoiceArray} _choicesItems
     * @param {any[]} _start
     * @param {boolean} _selectedAll
     */
    function resetInputDropdown(_choicesObj, _choicesItems, _start, _selectAll) {
        if ( _choicesObj ) {
            _choicesItems = initData(_choicesItems, _start, _selectAll);
            _choicesObj.clearStore().setChoices(_choicesItems);
        }
    }

    /**
     * update `_selectedValues` (local copy of `selectedValues`, which tracks all selected values). this also handles "Select All" and "Unselect All" cases.
     *
     * things get weird when the props `selectAll` is true and the "Select All" button is clicked:
     * - "select all" clicked
     *      => `onAddItem`  called
     *          => "select all" and any other items that were previously selected are programatically removed from the select items
     *              => `onRemoveItem` called, once per item to remove
     *          => all objects from `_choicesItems` are programatically added
     *              => `onAddItem` called, once per item in `_choicesItems`. but then, the `selectAllValue===false` branch is called, unlike in the original `onAddItem`
     * => in practice, onAddItem will add all items twice. to mitigate this, when clicking on `Select All`,
     *  - [...new Set()] is used to deduplicate `localSelectedValues`.
     *  - `dispatchLock` is used to block all the `onupdatevalues()` that would be called when adding each individual item to `localSelectedValues`, until all items have been added
     *  - `bufferedDispatch()` will be triggered when reassigning `selectedValues`. it will `onupdatevalues()`, once `dispatchLock` is freed and all items have been added.
     * @param {Object} e: the svelte event
     * @param {Choices} _choicesObj
     * @param {DropdownChoiceArray} _choicesItems
     * @param {any[]} _selectedValues
     * @param {string} _selectAllValue
     * @param {string} _unSelectAllValue
     * @returns {any[]} : the updated _selectedValues
     */
    const onAddItem = (e, _choicesObj, _choicesItems, _selectedValues, _selectAllValue, _unSelectAllValue) => {
        _selectedValues = $state.snapshot(_selectedValues);
        _choicesItems = $state.snapshot(_choicesItems);
        // select all
        if (e.detail.value === _selectAllValue) {
            useDispatchLock();
            // set `selectedValues` + unselect all previous choices and reselect all choices except the Select/Unselect ones.
            _choicesItems = _choicesItems.map(c =>
                [_selectAllValue, _unSelectAllValue].includes(c.value)
                    ? ({ ...c, selected: false })
                    : ({ ...c, selected: true })
            );
            _choicesObj
                .removeActiveItems()
                .clearChoices(true, true)  // removes all choices, selected or not. without that, `setValue` will extend existing choices with _choicesItems instead of replacing.
                .setValue(_choicesItems)
                .hideDropdown();
            _selectedValues = [...new Set(
                _choicesItems
                    .filter(c => c.selected===true)
                    .map(c => c.value)
            )];
        // unselect all
        } else if (e.detail.value === _unSelectAllValue) {
            _choicesObj
                .removeActiveItems()
                .hideDropdown();
            _selectedValues = [];
        // other cases
        } else {
            _selectedValues =
                multiple===true
                    ? [..._selectedValues, e.detail.value]
                    : [e.detail.value];
        }
        return [...new Set(_selectedValues)];
    };

    /**
     * @param {Object} e: the svelte event
     * @param {any[]} _selectedValues
     * @returns {any[]} : the updated _selectedValues
     */
    const onRemoveItem = (e, _selectedValues) =>
        $state.snapshot(_selectedValues).filter(s => s !== e.detail.value);

    const strip = s => s.replace(/<[^>]*>/g, "").trim();

    /**
     * @param {DropdownChoiceArray} _choicesItems: all the available choices
     * @param {boolean} _selectAll
     */
    function initChoices(_choicesItems, _selectAll) {
        const choicesTarget = document.getElementById(htmlId);

        choicesObj = new Choices(choicesTarget, {
            items: [],
            choices: _choicesItems,
            addChoices: false,
            addItems: false,
            removeItems: true,
            removeItemButton: multiple,
            searchEnabled: searchable,
            allowHTML: true,
            shouldSort: _selectAll ? false : true,  // if selectAll, then "Select all" "Remove all" should be on top.
            sorter: (a, b) => strip(a.label).localeCompare(strip(b.label)),  // alphanumeric sorting
            placeholderValue: placeholder,
            classNames: {
                item: ["choices__item", "dropdown-item"]
            },
            loadingText: appLang === "fr" ? "Chargement..." : "Loading...",
            noResultsText: appLang === "fr" ? "Pas de résultats" : "No results found",
            noChoicesText: appLang === "fr" ? "Pas de choix pour faire la sélection" : "No choices to choose from",
            itemSelectText: appLang === "fr" ? "Cliquer pour sélectionner" : "Press to select",
            uniqueItemText: appLang === "fr" ? "Seules des valeurs uniques peuvent être ajoutées" : "Only unique values can be added",
            customAddItemText: appLang === "fr" ? "Les valeurs ne répondent pas aux conditions attendues" : "Only values matching specific conditions can be added",
            removeItemIconText: appLang === "fr" ? "Retirer l'item" : "Remove item",
            addItemText: (value) =>
                appLang === "fr"
                    ? `Cliquer sur Entrer pour ajouter <b>${value}</b>`
                    : `Press Enter to add <b>"${value}"</b>`,
            removeItemLabelText: (value) =>
                appLang === "fr"
                    ? `Retirer l'item: ${value}`
                    : `Remove item: ${value}`,
            maxItemText: (maxItemCount) =>
                appLang === "fr"
                    ? `Seulement ${maxItemCount} items peuvent être ajoutées`
                    : `Only ${maxItemCount} items can be added`
        })

        // reassigning `selectedValues` will trigger a `onupdatevalues` (see `bufferedDispatch`)
        choicesTarget.addEventListener("addItem", (e) => {
            selectedValues = onAddItem(e, choicesObj, _choicesItems, selectedValues, selectAllValue, unSelectAllValue)
        });
        choicesTarget.addEventListener("removeItem", (e) => {
            selectedValues = onRemoveItem(e, selectedValues)
        })
    }

    /////////////////////////////////////////////////////

    onMount(() => {
        const _choicesItems = initData(choicesItems, start, selectAll);
        initChoices(_choicesItems, selectAll);
    })

    onDestroy(() => {
        choicesObj.destroy();
        choicesObj = undefined;
    })

    const selected = {
        plural: appLang === "en" ? "selected values" : "valeurs sélectionnées",
        singular: appLang === "en" ? "selected value" : "valeur sélectionnée",
    }
    $effect(() => {
        tooltipState.tooltipText = `${selectedValues.length} ${selected[selectedValues.length > 1 ? 'plural' : 'singular']}`;
    })

    /** dispatching of selected elements to the parent component happens when `selectedValues` is updated and `dispatchLock` is set to false. this avoids intermediate calls to `onupdatevalues` when selecting all elements. */
    $effect(() => {
        bufferedDispatch(selectedValues, dispatchLock);
    });
</script>


<div class="input-dropdown-select-wrapper">
    {#if title!==undefined}
        <label for={htmlId}>{title}</label>
    {/if}
    <div class="input-dropdown-select {multiple ? 'is-multiple' : 'is-single'}
            {multiple && selectedValues.length ? 'is-flex is-justify-content-flex-start is-align-items-center' : ''}"
            class:light-display={lightDisplay}>
        {#if multiple}
            {#if selectedValues.length}
                <span class="is-relative">
                    <span id={counterHtmlId} class="input-dropdown-count tag m-1">
                        { selectedValues.length }
                    </span>
                    <TooltipGeneric targetHtmlId={counterHtmlId} {tooltipState}/>
                </span>
            {/if}
            <select id={htmlId} name={htmlId} aria-label={title} class="m-1" multiple></select>
        {:else}
            <select id={htmlId} name={htmlId} aria-label={title} class="m-1"></select>
        {/if}
    </div>

</div>


<style>
    .input-dropdown-count {
        border-radius: 1rem;
        border: var(--default-border);
    }
    .input-dropdown-select.is-multiple :global(.choices) {
        flex-grow: 2;
    }

    /** CHOICES.JS STYLING */
    /** basic styles */
    :global(.choices__inner),
    :global(.choices__list--dropdown),
    :global(.dropdown-item) {
        background-color: var(--bulma-body-background-color);
        color: var(--bulma-body-background);
        font-size: var(--bulma-body-font-size);
    }
    :global(.choices__list) {
        padding: 0;
    }
    :global(.choices__list--dropdown) {
        z-index: 7;
    }
    /** selected items wrapper style */
    :global(.choices__inner) {
        padding: 1px;
        padding-bottom: 1px !important;
        min-height: 30px;
        max-height: 45px;
        overflow-y: auto;
        border: var(--default-border);
        border-radius: var(--bulma-burger-border-radius);
    }
    /** selected item (single and multi) */
    :global(.choices__inner .dropdown-item) {
        border-radius: 1rem;
        padding-left: 10px;
        font-weight: normal;
        font-size: 12px;
        margin-bottom: -0.5em;
    }
    .input-dropdown-select.is-multiple :global(.choices__inner .dropdown-item) {
        background-color: var(--contrasted);
        color: var(--bulma-text);
        border: var(--default-border);
    }
    .input-dropdown-select.is-multiple :global(.choices__inner .dropdown-item .choices__button) {
        padding-right: 0.5em;
        border-left: none;
        margin-left: 0;
        background-image: none;
        background-color: var(--bulma-text);
        mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M6.99486 7.00636C6.60433 7.39689 6.60433 8.03005 6.99486 8.42058L10.58 12.0057L6.99486 15.5909C6.60433 15.9814 6.60433 16.6146 6.99486 17.0051C7.38538 17.3956 8.01855 17.3956 8.40907 17.0051L11.9942 13.4199L15.5794 17.0051C15.9699 17.3956 16.6031 17.3956 16.9936 17.0051C17.3841 16.6146 17.3841 15.9814 16.9936 15.5909L13.4084 12.0057L16.9936 8.42059C17.3841 8.03007 17.3841 7.3969 16.9936 7.00638C16.603 6.61585 15.9699 6.61585 15.5794 7.00638L11.9942 10.5915L8.40907 7.00636C8.01855 6.61584 7.38538 6.61584 6.99486 7.00636Z'/%3E%3C/svg%3E") center / contain no-repeat;
    }
    /** selected item (multi placeholder) */
    :global(.choices__item.choices__placeholder) {
        background-color: var(--bulma-body-background-color);
        color: var(--bulma-body-color);
        font-size: var(--bulma-body-font-size);
        border: none;
        margin: 0;
    }
    /** selected item (single placeholder) */
    :global(.choices__input) {
        margin: 0;
        padding: 0.75em 0 8px 10px;
        background-color: transparent;
        color: var(--bulma-body-background);
        font-size: 0.9em;
    }
    /** selected item (single) */
    :global(.choices__list--single .choices__item) {
        width: fit-content;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        max-width: 100%;
    }
    :global(.choices__list--single .choices__button) {
        background-color: white;
    }
    /** `lightDisplay` specific options:
        - if the selected item has a prefix, hide the label and only display the prefix
    */
    :global(.input-dropdown-select.light-display .choices__inner .choices__item[aria-selected="true"]:has(.dropdown-prefix-wrapper) .dropdown-prefix-text) {
        display: none;
    }
    /** dropdown style */
    :global(.choices__list--dropdown) {
        z-index: 10 !important;
    }
    :global(.choices__list--dropdown .dropdown-item.is-highlighted) {
        background-color: var(--bulma-link) !important;
        color: white;
    }
</style>
