<script>
    import { onMount } from "svelte";
    import {appLang, modules} from "../../constants";
    import { similarityStore } from "./similarityStore.js";
    import {errorMsg} from "../../utils.svelte.js";

    import Table from "../../Table.svelte";
    import SimilarityPage from "./SimilarityPage.svelte";
    import SimilarityToolbar from "./SimilarityToolbar.svelte";

    const { fetchSimilarity, comparedRegions, loading } = similarityStore;
    let { witnessStore } = $props();

    onMount(() => {
        if (modules.includes("similarity")){
            fetchSimilarity();
        }
    });
</script>

<!--TODO add field with autocomplete to ask for similarity for a new witness-->
<!--TODO order similar witnesses according to a metric-->

{#if modules.includes("similarity")}
    {#if Object.keys($comparedRegions).length}
        <SimilarityToolbar/>
    {/if}
    {#if $loading}
        <Table>
            <tr class="faded is-center">
                <td>{appLang === "en" ? "Retrieving similarities..." : "Récupération des similarités..."}</td>
            </tr>
        </Table>
    {:else if $errorMsg}
        <Table>
            <tr class="faded is-center">
                {#if appLang === "en"}
                    <td>Error when retrieving similarities: {$errorMsg}</td>
                {:else}
                    <td>Erreur lors de la récupération des similarités : {$errorMsg}</td>
                {/if}
            </tr>
        </Table>
    {:else}
        <SimilarityPage {witnessStore}/>
    {/if}
{/if}
