<script>
    import Record from "./Record.svelte";

    import {recordsSelection} from "../selection/selectionStore.js";
    const { selected, nbSelected } = recordsSelection;

    import SelectionBtn from "../selection/SelectionBtn.svelte";
    import { appLang, appName, webappName, model2title } from "../constants";
    import SelectionModal from "../selection/SelectionModal.svelte";
    import RecordSearch from "./RecordSearch.svelte";
    import Pagination from "../Pagination.svelte";
    import Modal from "../Modal.svelte";

    import { setContext } from "svelte";

    /**
     * @typedef {Object} Props
     * @property {string} [modelName]
     * @property {string} [modelTitle]
     * @property {any} [searchFields]
     */

    /** @type {Props} */
    let { modelName = "", modelTitle = "", searchFields = [] } = $props();

    setContext("modelName", () => modelName);
    setContext("modelTitle", () => modelTitle);

    import { createRecordsStore } from "./recordStore.js";
    import Set from "./Set.svelte";
    import Treatment from "./Treatment.svelte";
    import {i18n} from "../utils.svelte.js";
    // svelte-ignore state_referenced_locally
    const recordsStore = createRecordsStore(modelName);
    const { pageRecords, resultPage, resultNumber } = $derived(recordsStore);

    let selectedRecords = $derived($selected);
    let selectionLength = $derived($nbSelected);

    // TODO make result count appear + filter name
    // svelte-ignore state_referenced_locally
    const addUrl = modelName.includes("treatment") ? `/${appName}/${modelName}/add/` : `/${appName}-admin/${webappName}/${modelName}/add/`
    const importUrl = `/${appName}/treatment/add/?task_type=import`
</script>

<Modal/>

<SelectionBtn {selectionLength}/>

<RecordSearch {recordsStore} {searchFields}/>

<span class="is-right">
    {#if !modelTitle.includes("set")}
        <a href="{addUrl}" class="button is-rounded is-link mb-4"
           title='{appLang === "en" ? "Add" : "Ajouter"}'>
            <i class="fa-solid fa-plus"></i>
            <span>{appLang === "en" ? "Add" : "Ajouter"}</span>
        </a>
    {/if}
    <a href="{importUrl}" class="button is-rounded is-link mb-4 ml-4 is-dark"
       title='{appLang === "en" ? "Import" : "Importer"}'>
        <i class="fa-solid fa-file-import"></i>
        <span>{appLang === "en" ? "Import" : "Importer"}</span>
    </a>
</span>

{#await resultPage}
    <div class="faded is-center">
        {appLang === "en" ? "Retrieving records..." : "Récupération des enregistrements..."}
    </div>
{:then _}
    {#if $pageRecords.length !== 0}
        <Pagination store={recordsStore} nbOfItems={$resultNumber}/>
        <div>
            {#each $pageRecords as item (item.id)}
                {#if item.class.includes("Treatment")}
                    <Treatment {item} {recordsStore}/>
                {:else if item.class.includes("Set")}
                    <Set {item} {recordsStore}/>
                {:else}
                    <Record {item} {recordsStore}/>
                {/if}
            {:else}
                <p>{appLang === "en" ? "No records found" : "Aucun enregistrement trouvé"}</p>
            {/each}
        </div>
        <Pagination store={recordsStore} nbOfItems={$resultNumber}/>
    {/if}
{:catch error}
    <div class="faded is-center">
        {appLang === "en" ? "Error when retrieving records: " : "Erreur lors de la récupération des enregistrements : "}
        {error}
    </div>
{/await}

<SelectionModal {selectionLength} selectionStore={recordsSelection}>
    {#each Object.entries(selectedRecords) as [type, selectedItems]}
        {#if Object.values(selectedItems).length > 0 && type in model2title && type !== "User"}

            <h3>{i18n(type)}</h3>
            <table class="table pl-2 is-fullwidth">
                <tbody>
                {#each Object.entries(selectedItems) as [id, meta]}
                    <tr>
                        <th class="is-narrow is-3">
                            <span class="tag px-2 py-1 mb-1 is-dark is-rounded">#{id}</span>
                        </th>
                        <td>
                            <a href="{meta.url}" target="_blank">{meta.title}</a>
                        </td>
                        <td class="is-narrow">
                            <button class="delete" aria-label="close" onclick={() => recordsSelection.remove(id, type)}></button>
                        </td>
                    </tr>
                    <!--{:else}-->
                    <!--    <tr>-->
                    <!--        <td>-->
                    <!--            {appLang === 'en' ? 'No documents in selection' : 'Aucun document sélectionné'}-->
                    <!--        </td>-->
                    <!--    </tr>-->
                {/each}
                </tbody>
            </table>
        {/if}
    {:else}
        <tr>
            <td>
                {appLang === "en" ? "No documents in selection" : "Aucun document sélectionné"}
            </td>
        </tr>
    {/each}
</SelectionModal>
