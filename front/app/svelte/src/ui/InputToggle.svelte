<!--
    emits:
    - "updateChecked" @type {boolean}

    good to know:
    - resetting is done by getting the `resetTrigger` context which holds a writable store, subscribing to it, and when it updates, triggering `resetInputCheckbox`
-->
<script>
    import { getContext } from "svelte";
    import TooltipGeneric from "./TooltipGeneric.svelte";

    /**
     * @typedef {Object} Props
     * @property {String} toggleLabel
     * @property {String} [toggleDesc]
     * @property {Boolean} [start]
     * @property {Boolean} [buttonDisplay]
     */

    /** @type {Props} */
    let { toggleLabel, toggleDesc, start = false, buttonDisplay = false, onupdatechecked } = $props();

    const htmlId = `input-toggle-${window.crypto.randomUUID()}`;

    const resetTriggerContext = getContext("resetTrigger");
    const unsub = resetTriggerContext?.subscribe(resetInputCheckbox);
    $effect(() => () => unsub?.());

    // svelte-ignore state_referenced_locally
    let isChecked = $state(start);

    // update state and dispatch new value
    function setChecked(value) {
        isChecked = value;
        onupdatechecked(isChecked);
    }

    function resetInputCheckbox() {
        setChecked(start);
    }
    const toggleOnClick = () => setChecked(!isChecked);
</script>

<button type="button" id={htmlId} name={htmlId} aria-label={toggleLabel} onclick={toggleOnClick}
        class="input-checkbox-wrapper is-ghost is-flex is-align-items-center is-justify-content-center p-2 pl-3 pr-3"
        class:is-checked={isChecked} class:is-clickable={buttonDisplay} class:button={buttonDisplay}>
    <span class="switch mr-2">
        <span class="switch-control">
            <span class="switch-spot"></span>
        </span>
    </span>
    <span class="label">{toggleLabel}</span>
    {#if toggleDesc}
        <TooltipGeneric targetHtmlId={htmlId} tooltipText={toggleDesc}/>
    {/if}
</button>

<style>
    .input-checkbox-wrapper {
        transition: background-color var(--default-transition);
    }
    .switch {
        /*display: inline-block;*/
        width: 35px;
        height: 17px;
        border-radius: 1rem;
        border: var(--default-border);
        background-color: var(--contrasted);
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .switch-control {
        background-color: white;
        display: inline-block;
        border-radius: 1rem;
        border: var(--default-border);
        height: 16px;
        width: 16px;
        transform: translateX(-60%);
        transition: transform .3s;
    }
    .is-checked .switch {
        background-color: var(--bulma-link);
    }
    .is-checked .switch-control {
        transform: translateX(55%);
    }
    .input-checkbox-wrapper .label {
        font-weight: var(--bulma-body-weight);
    }
    .label {
        font-size: 0.9rem;
    }
</style>
