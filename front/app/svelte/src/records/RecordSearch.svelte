<script>
    import { onMount } from "svelte";
    import { appLang } from "../constants";
    import Autocomplete from "./Autocomplete.svelte";

    let { recordsStore, searchFields = [] } = $props();

    const { recordSearch, searchParams } = $derived(recordsStore);
    let formData = $state({});

    function handleSearch(event) {
        event.preventDefault();
        recordSearch(formData);
    }

    function isAutocomplete(field) {
        return field.type.includes("ChoiceField") && field.choices.length > 5;
    }

    /**
     * @param {object} field
     * @param {{ id: string?, label: string }} el
     */
    function handleSelect(field, el) {
        formData[field.name] = el.id;
    }

    const _isMulti = field => field.type.includes("Multiple");

    onMount(() => {
        // fill search form according to URL search params
        const params = $searchParams ?? new URLSearchParams(window.location.search);
        searchFields.forEach(field => {
            formData[field.name] = params.get(field.name) || field.initial || "";
        });
    });
</script>

{#if searchFields.length > 0}
    <form onsubmit={handleSearch} class="is-center pb-3">
        <article class="message fixed-grid">
            <!-- Full-text search -->
            {#each searchFields as field}
                {#if field.name === "search"}
                    <div class="search-field field columns pb-3">
                        <label for={field.name} class="label column is-small is-2">{field.label}</label>
                        <div class="control has-icons-right column is-10">
                            <input type='text' class='input is-small is-wide' id={field.name} name={field.name} bind:value={formData[field.name]}>
                        </div>
                    </div>
                {/if}
            {/each}

            <!-- Other fields -->
            <div class="grid">
                {#each searchFields as field}
                    {#if field.name !== "search"}
                        <div class="search-field field columns is-middle">
                            <label for={field.name} class="label column is-small is-3">{field.label}</label>
                            <div class="control has-icons-right column is-9">
                                {#if field.type.includes("ChoiceField")}
                                    {#if isAutocomplete(field)}
                                        <Autocomplete
                                            items={field.choices}
                                            name={field.name}
                                            id={field.name}
                                            onelselect={(el) => handleSelect(field, el)}
                                        />
                                    {:else}
                                        {@const isMulti = _isMulti(field)}
                                        <div class="select is-small is-wide" class:is-multiple={isMulti}>
                                            <select id={field.name} name={field.name} bind:value={formData[field.name]} class="is-wide"
                                                    {...isMulti ? { size: 3, multiple: true } : {}}>
                                                {#if !isMulti}
                                                    <option value="" disabled selected class="faded">
                                                        {appLang === "en" ? "Select" : "Sélectionner"} ...
                                                    </option>
                                                {/if}
                                                {#each field.choices as choice}
                                                    <option value={choice.id}>{choice.label}</option>
                                                {/each}
                                            </select>
                                        </div>
                                    {/if}
                                {:else if field.type === "BooleanField"}
                                    <input type='checkbox' id={field.name} name={field.name} bind:checked={formData[field.name]}>
                                {:else if field.type.includes("Date")}
                                    <input type='date' class='input is-small is-wide' id={field.name} name={field.name} bind:value={formData[field.name]}>
                                {:else if field.type === "IntegerField" || field.type === "FloatField"}
                                    <input type='number' class='input is-small is-wide' id={field.name} name={field.name} bind:value={formData[field.name]}>
                                {:else}
                                    <input type='text' class='input is-small is-wide' id={field.name} name={field.name} bind:value={formData[field.name]}>
                                {/if}
                            </div>
                        </div>
                    {/if}
                {/each}
            </div>
        </article>

        <div class="panel-block columns">
            <button type="submit" class="button is-link is-outlined is-fullwidth">
                <i class="fa-solid fa-magnifying-glass"></i>
                {appLang === "en" ? "Search" : "Rechercher"}
            </button>
        </div>
    </form>
{/if}

<style>
    .search-field {
        margin-bottom: .2rem;
    }
    label {
        text-align: left;
        padding-left: 2.5em;
    }
</style>
