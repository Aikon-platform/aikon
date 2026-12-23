<!-- a super generic tooltip (text that appears on top of an element)
    that is displayed when the `targetEl` is clicked or hovered.

    if a targetHtmlId is passed, `targetEl` will be `targetHtmlId`.
    else, the direct parent of the current `TooltipGeneric` will be used.

    props:
    - tooltipText (string)
        text displayed on tooltip hover.
    - targetHtmlId (string)
        the html ID of the element for which we want to listen to events.
-->
<script>
import { onMount, onDestroy } from "svelte";

/**
 * @typedef {Object} Props
 * @property {string} [tooltipText]
 * @property {any} [targetHtmlId]
 */

/** @type {Props} */
let { tooltipText = "", targetHtmlId } = $props();

let tooltipEl;

// set the width of a tooltip based on the value of tooltipText
const tooltipWidthClass = $derived(
    tooltipText.length > 100 ? "tooltip-wide"
        : tooltipText.length > 20 ? "tooltip-mid"
            : "tooltip-thin"
);

let targetEl = undefined;
let displayTooltip = $state(false);

const show = () => displayTooltip = true;
const hide = () => displayTooltip = false;

onMount(() =>  {
    targetEl =
        targetHtmlId ?
            document.getElementById(targetHtmlId) :
            tooltipEl.parentElement;
    if ( targetHtmlId && !targetEl ) {
        console.error(`TooltipGeneric: element with ID ${targetHtmlId} not found, defaulting to the parent element`);
        targetEl = tooltipEl.parentElement;
    }
    targetEl.addEventListener("mouseenter", show);
    targetEl.addEventListener("mouseleave", hide);
    targetEl.addEventListener("click", show);
})
onDestroy(() => {
    targetEl?.removeEventListener("mouseenter", show);
    targetEl?.removeEventListener("mouseleave", hide);
    targetEl?.removeEventListener("click", show);
})
</script>

<span bind:this={tooltipEl} class="tooltip {tooltipWidthClass} {displayTooltip ? 'display' : ''}">
    {tooltipText}
</span>

<style>
.tooltip {
    font-size: 0.8em;
}
.tooltip.display {
    visibility: visible;
    opacity: 1;
}
.tooltip-thin {
    width: auto; /** very thin by default */
}
.tooltip-mid {
    width: max(150px, 20vw);
    white-space: normal;
}
.tooltip-wide {
    width: max(300px, 30vw);
    white-space: normal;
}
</style>
