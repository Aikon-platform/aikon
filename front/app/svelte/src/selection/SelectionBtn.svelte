<script>
    import { run } from 'svelte/legacy';

    import { appLang } from "../constants";
    import { openModal } from "../utils.svelte";
    /**
     * @typedef {Object} Props
     * @property {number} [selectionLength]
     */

    /** @type {Props} */
    let { selectionLength = 0 } = $props();

    let previousLength = $state(selectionLength);
    $effect.pre(() => {
        if (selectionLength !== previousLength) {
            const isIncreasing = selectionLength > previousLength;
            previousLength = selectionLength;

            const button = document.getElementById("btn-content");
            if (button) {
                button.animate([
                    { transform: isIncreasing ? "translateY(-7px)" : "translateX(-5px)" },
                    { transform: isIncreasing ? "translateY(7px)" : "translateX(5px)" },
                    { transform: "translate(0)" }
                ], {
                    duration: 300,
                    easing: "cubic-bezier(0.65, 0, 0.35, 1)"
                });
            }
        }
    });
</script>

<div class="set-container">
    <button id="set-btn" class="button px-5 py-4 is-link" data-target="selection-modal" use:openModal>
        <span id="btn-content">
            <i class="fa-solid fa-book-bookmark"></i>
            {appLang === "en" ? "Selection" : "Sélection"}
            ({selectionLength})
        </span>
    </button>
</div>

<style>
    .set-container {
        display: flex;
        justify-content: flex-end;
        gap: 10px;
        position: fixed;
        bottom: 0;
        right: 0;
        z-index: 10;
    }
    #set-btn {
        border-radius: 0;
    }
</style>
