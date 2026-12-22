<script>
    import { setContext } from "svelte";
    import { refToIIIF, loading } from "../utils.svelte.js";
    import { appLang, regionsType, modules } from "../constants";

    import { createWitnessStore } from "./witnessStore.js";
    import { regionsSelection } from "../selection/selectionStore.js";
    const { selected, nbSelected, remove } = regionsSelection;
    import { regionsStore } from "../regions/regionsStore.js";
    const { allRegions, fetchAll } = regionsStore;

    import Layout from "../Layout.svelte";
    import WitnessPanel from "../witness/WitnessPanel.svelte"
    import SelectionBtn from "../selection/SelectionBtn.svelte";
    import Modal from "../Modal.svelte";
    import ExtractionButtons from "../regions/ExtractionButtons.svelte";
    import ActionButtons from "../regions/ActionButtons.svelte";
    import Similarity from "../regions/similarity/Similarity.svelte";
    import PageRegions from "../regions/PageRegions.svelte";
    import SelectionModal from "../selection/SelectionModal.svelte";
    import Vectorization from "../regions/vectorization/Vectorization.svelte";
    import Viewer from "../witness/ViewerIframe.svelte";
    import ExportButtons from "../regions/vectorization/ExportButtons.svelte";
    import Regions from "../regions/Regions.svelte";
    import { activeLayout } from "../ui/tabStore.js";

    /**
     * @typedef {Object} Props
     * @property {boolean} [isValidated]
     * @property {any} [witness]
     * @property {string} [editUrl]
     * @property {string} [viewTitle]
     */

    /** @type {Props} */
    let {
        isValidated = false,
        witness = {},
        editUrl = "",
        viewTitle = ""
    } = $props();

    const witnessStore = $derived(createWitnessStore(witness.digits));

    setContext("witness", () => witness);
    setContext("isValidated", () => isValidated);

    let selectedRegions = $derived($selected);
    let selectionLength = $derived($nbSelected);
    let areSelectedRegions = $derived(selectionLength > 0);

    const baseUrl = `${window.location.origin}${window.location.pathname}`;
    const currentRegionId = parseInt(baseUrl.split("regions/")[1].replace("/", ""));

    const tabList = $state({
        viewer: appLang === "en" ? "Viewer" : "Visionneuse",
        all: appLang === "en" ? "All regions" : "Toutes les régions",
        page: appLang === "en" ? "Per page" : "Par page",
    });

    if (modules.includes("similarity")) {
        tabList.similarity = appLang === "en" ? "Similarity" : "Similarité";
    }
    if (modules.includes("vectorization")) {
        tabList.vectorization = appLang === "en" ? "Vectorization" : "Vectorisation";
    }
</script>

<Modal/>

<SelectionBtn {selectionLength}/>

<Layout {tabList}>
    {#snippet sidebar()}
        <div>
            <WitnessPanel {witness} {editUrl} {viewTitle}/>
        </div>
    {/snippet}

    {#snippet content()}
        <div>
            {#if !witnessStore.hasDigit()}
                <article class="message is-warning">
                    <div class="message-body">
                        {appLang === "en" ? "This witness has no digitization." : "Ce témoin n'a pas de numérisation."}
                    </div>
                </article>
            {:else}
                <div id="nav-actions">
                    <div class="actions grid">
                        <div class="cell">
                            {#if $activeLayout === "all" || $activeLayout === "page"}
                                <ActionButtons {witnessStore}/>
                            {:else if $activeLayout === "vectorization"}
                                <ExportButtons/>
                            {/if}
                        </div>
                    </div>
                </div>

                {#if $activeLayout === "viewer"}
                    <Viewer {witnessStore}/>

                {:else if $activeLayout === "all"}
                    <div class="grid is-gap-2 mt-5">
                        {#await fetchAll}
                            <div class="faded is-center">
                                {appLang === "en" ? "Retrieving regions..." : "Récupération des régions..."}
                            </div>
                        {:then _}
                            {#if Object.values($allRegions).length}
                                <Regions items={Object.values($allRegions)}/>
                            {:else}
                                <ExtractionButtons {currentRegionId} {baseUrl}/>
                            {/if}
                        {:catch error}
                            <div>Error when retrieving regions: {error}</div>
                        {/await}
                    </div>

                {:else if $activeLayout === "page"}
                    <PageRegions {witnessStore}/>

                {:else if $activeLayout === "similarity"}
                    <Similarity {witnessStore}/>

                {:else if $activeLayout === "vectorization"}
                    <Vectorization/>
                {/if}
            {/if}
        </div>
    {/snippet}
</Layout>

<SelectionModal {selectionLength} selectionStore={regionsSelection}>
    {#if areSelectedRegions}
        <div class="fixed-grid has-6-cols">
            <div class="grid is-gap-2">
                {#each Object.entries(selectedRegions) as [type, selectedItems]}
                    {#each Object.entries(selectedItems) as [id, meta]}
                        <div class="selection cell">
                            <figure class="image is-64x64 card">
                                <img src="{refToIIIF(meta.img, meta.xywh, '96,')}" alt=""/>
                                <div class="overlay is-center">
                                    <span class="overlay-desc">{meta.title}</span>
                                </div>
                            </figure>
                            <button class="delete region-btn" onclick={() => remove(id, regionsType)}
                                    title="{appLang === 'en' ? 'Remove from selection' : 'Retirer de la sélection'}">
                            </button>
                        </div>
                    {/each}
                {/each}
            </div>
        </div>
    {:else}
        <div>{appLang === "en" ? "No regions in selection" : "Aucune région sélectionnée"}</div>
    {/if}
</SelectionModal>

<style>
    .selection {
        position: relative;
        width: 64px;
    }
    .overlay {
        font-size: 50%;
    }
</style>
