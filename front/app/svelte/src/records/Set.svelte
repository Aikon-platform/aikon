<script>
    import Item from "./Item.svelte";
    import {appLang, appName} from "../constants.js";
    import { showMessage } from "../utils";
    import { csrfToken } from "../constants.js";

    export let item;
    export let recordsStore;

    import { recordsSelection, regionsSelection } from "../selection/selectionStore.js";
    import {refToIIIF} from "../utils.js";

    const { isSetSelected: isDocSetSelected } = recordsSelection;
    $: docSetSelected = $isDocSetSelected(item);

    const { isSetSelected: isRegionSetSelected } = regionsSelection;
    $: regionSetSelected = $isRegionSetSelected(item);

    function getColor(status) {
        if (!status) return "is-dark";
        if (status === "CANCELLED") return "is-info";
        if (status === "ERROR") return "is-danger";
        if (status === "IN PROGRESS") return "is-warning";
        if (status === "PENDING") return "is-info";
        if (status === "STARTED") return "is-info";
        if (status === "SUCCESS") return "is-success";
        return "is-dark";
    }

    /**
     *  TODO: add notifications (error/success) + load/unload from selection buttons broken
     */
    /**
     * @param {int} dsId - the docset's ID
     */
    async function duplicateDocSet(dsId) {
        console.log("duplicateDocSet", dsId);
        const r = await fetch(`${window.location.origin}/document-set/${dsId}/duplicate`, {
            method: "POST",
            headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken },
            body: ""
        })
        if (!r.ok) {
            console.error(r);
        } else {
            // redirect to reload page
            window.location.href = window.location.href;
        }
    }


    import {getColNb} from "../utils.js";

    let innerWidth = 0;
    $: colNb = getColNb(innerWidth);

    const setType = {
        documentSet: "document-set",
        regionSet: "region-set",
        clusterSet: "cluster-set",
    };

    $: exportType = setType[item.selection.type];
</script>

<svelte:window bind:innerWidth/>

<Item {item} {recordsStore}>
    <div slot="buttons">
        {#if item.selection.type === "documentSet"}
            <button class="button" class:is-inverted={docSetSelected} on:click={() => recordsSelection.toggleSet(item)}>
                {#if appLang === "en"}
                    {docSetSelected ? "Unload from" : "Load to"} document selection
                {:else}
                    {docSetSelected ? "Retirer de la" : "Charger dans la"} sélection de documents
                {/if}
            </button>
        {:else if item.selection.type === "regionSet"}
            <button class="button" class:is-inverted={regionSetSelected} on:click={() => regionsSelection.toggleSet(item)}>
                {#if appLang === "en"}
                    {regionSetSelected ? "Unload from" : "Load to"} region selection
                {:else}
                    {regionSetSelected ? "Retirer de la" : "Charger dans la"} sélection de régions
                {/if}
            </button>
        {/if}
        <button on:click={() => duplicateDocSet(item.id)} class="button">
            <span class="iconify mr-1" data-icon="mdi:content-copy"></span>
            { appLang==="en" ? "Duplicate" : "Dupliquer" }
        </button>


        <div class="dropdown is-hoverable">
            <div class="dropdown-trigger">
                <button class="button is-link" class:is-inverted={docSetSelected || regionSetSelected}>
                    <i class="fa-solid fa-file-export"/>
                    {appLang === "en" ? "Export" : "Exporter"}
                </button>
            </div>
            <div class="dropdown-menu">
                <div class="dropdown-content">
                    <a class="dropdown-item" target="_blank" href="/{appName}/{exportType}/{item.id}/json">
                        {appLang === "en" ? "JSON API" : "API JSON"}
                    </a>
                    <a class="dropdown-item" target="_blank" href="/{appName}/{exportType}/{item.id}/zip">ZIP</a>
                </div>
            </div>
        </div>
    </div>

    <div slot="body">
        <div class="tags container">
            {#each Object.entries(item.treatments) as [id, meta]}
                <a href="{meta.url}" class="tag is-rounded is-small {getColor(meta.status)}">
                    {meta.task_type} #{id}
                </a>
            {/each}
        </div>

        {#if item.selection.type === "documentSet"}
            <div class="grid">
                {#each Object.entries(item.selection?.selected || {}).filter(([modelName]) => modelName !== "User") as [modelName, selectedRecords]}
                    {#each Object.entries(selectedRecords) as [id, meta]}
                        <div>
                            <span class="tag is-rounded is-accent">{modelName} #{id}</span>
                            {meta.title}
                        </div>
                    {/each}
                {/each}
            </div>
        {:else if item.selection.type === "regionSet"}
            {@const regions = Object.entries(item.selection?.selected || {})
                .filter(([modelName]) => modelName !== "User")
                .flatMap(([, selectedRecords]) => Object.entries(selectedRecords))}
            <div class="fixed-grid has-{colNb * 2}-cols is-center">
                <div class="grid mb-0">
                    {#each regions.slice(0, colNb * 2) as [id, meta]}
                        <figure class="image is-64x64 card region-card">
                            <img class="region-icon" src={refToIIIF(meta.img)} alt="Extracted region"/>
                        </figure>
                    {/each}
                </div>
                {#if regions.length > colNb * 2}
                    <div class="tag">
                        {regions.length - colNb * 2}
                        {#if appLang === "en"}
                            more regions
                        {:else}
                            régions supplémentaires
                        {/if}
                    </div>
                {/if}
            </div>
        {/if}
    </div>
</Item>

<style>
    .region-icon {
        object-fit: contain;
        height: 100%;
    }
</style>
