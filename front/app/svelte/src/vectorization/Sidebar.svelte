<script>
    let { onupdateelement } = $props()

    let color = $state("");
    let strokeWidth = $state("");

    const colors = ["red", "green", "blue", "yellow", "black"];
    const strokeWidths = ["1", "2", "3", "4", "5"];

    /**
     * NOTE: updateColor, updateStrokeWidth, deleteElement are unused?
     */
    function updateColor(event) {
        onupdateelement({property: "stroke", value: event.target.value });
    }

    function updateStrokeWidth(event) {
        onupdateelement({ property: "stroke-width", value: event.target.value });
    }

    function deleteElement() {
        onupdateelement({ property: "remove" });
    }
</script>

<div>
    <label>
        Color:
        <select onchange={updateColor} bind:value={color}>
            <option value="" disabled>Select color</option>
            {#each colors as col}
                <option value={col}>{col}</option>
            {/each}
        </select>
    </label>
    <label>
        Stroke Width:
        <select onchange={updateStrokeWidth} bind:value={strokeWidth}>
            <option value="" disabled>Select stroke width</option>
            {#each strokeWidths as sw}
                <option value={sw}>{sw}</option>
            {/each}
        </select>
    </label>
    <button onclick={deleteElement}>Delete Element</button>
</div>
