<script>
    import {onDestroy} from "svelte";
    import {writable, get} from "svelte/store";
    import InputDropdown from "../../ui/InputDropdown.svelte";
    import Pagination from "../../Pagination.svelte";
    import RegionCard from "../../regions/RegionCard.svelte";
    import RegionModal from "../../regions/modal/RegionModal.svelte";
    import RegionTabs from "../../regions/modal/RegionTabs.svelte";
    import PairCategoryToolbar from "../../regions/similarity/PairCategoryToolbar.svelte";
    import CategoryFilter from "../sidebar/CategoryFilter.svelte";
    import HistogramFilter from "./HistogramFilter.svelte";
    import {typeInfo} from "../../regions/similarity/similarityType.js";
    import {pairCats} from "../documentSetStore.js";
    import {colorDot, i18n, initPagination, pageUpdate, shorten, syncStoreWithURL} from "../../utils.svelte.js";
    import {connectedComponents} from "../clusters/clusterStore.js";
    import {pageSize} from "../../constants.js";

    /**
     * @typedef {Object} Props
     * @property {any} documentSetStore
     * @property {any} pairs - pairs already filtered by selected documents (and score if enabled)
     * @property {any} witnesses - [{id, title, color}]
     * @property {any} witOfDigit - Map<digitId, witnessId>
     */

    /** @type {Props} */
    let {
        documentSetStore,
        pairs,
        witnesses,
        witOfDigit
    } = $props();

    const {imageNodes, sortedDocumentNodes, patchPairs} = $derived(documentSetStore);

    const CATS = [1, 2, 3, 5];
    /** uncategorized pairs (0) are only listed when comparing exactly 2 witnesses */
    const UNCAT = 0;
    const t = {
        witnesses: {en: "Witnesses (both images)", fr: "Témoins (deux images)"},
        noPair: {en: "No pair for these filters", fr: "Aucune paire pour ces filtres"},
        bar: {en: "{s} / {c} {type} pair(s). Click to show / hide", fr: "{s} / {c} paire(s) {type}. Cliquer pour afficher / masquer"},
    };

    const unsubscribers = [];
    const [witnessFilter, categoryFilter, typeFilter] = ["pwit", "pcat", "ptype"].map(urlParam => {
        const store = writable(new Set());
        unsubscribers.push(store.subscribe(syncStoreWithURL(store, urlParam, "set")));
        return store;
    });
    onDestroy(() => unsubscribers.forEach(unsubscribe => unsubscribe()));

    const currentPage = writable(1);
    initPagination(currentPage, "pp");
    const pager = {currentPage, handlePageUpdate: pageNb => pageUpdate(pageNb, currentPage, "pp")};

    const setFilter = (store, values) => {
        store.set(values);
        pager.handlePageUpdate(1);
    };

    const toggle = (store, value) => {
        const values = new Set(get(store));
        values.has(value) ? values.delete(value) : values.add(value);
        setFilter(store, values);
    };

    const setWitnesses = ids => ids.join() !== [...$witnessFilter].join() && setFilter(witnessFilter, new Set(ids));

    /** counts pairs per key, a pair can have several keys: {key: nb} */
    const countBy = (pairList, keysOf) => pairList.reduce((counts, pair) => {
        keysOf(pair).forEach(key => counts[key] = (counts[key] ?? 0) + 1);
        return counts;
    }, {});

    const typeOf = pair => [pair.similarityType];
    const typeIcon = type => `<span class="icon is-small is-align-self-center" title="${typeInfo[type].title}">${typeInfo[type].svg}</span>`;
    const barTitle = (total, selected, type) => i18n("bar", t).replace("{s}", selected).replace("{c}", total).replace("{type}", typeInfo[type].title);

    /** lexicographic comparison of two arrays of numbers */
    const compareKeys = (a, b) => a.reduce((diff, value, i) => diff || value - b[i], 0);
    /** document order: [sidebar rank of the digitization, page, y] */
    const position = (docRank, img) => [docRank.get(img.digit), img.canvas, +img.xywh?.[1] || 0];

    /** applies witness, category and type filters, returning the counts displayed by each filter */
    function filterPairs(allPairs, witOfDigit, cats, witnessIds, catIds, typeIds) {
        const isSelected = digit => witnessIds.has(witOfDigit.get(digit));
        const scopePairs = allPairs.filter(p =>
            pairCats(p).some(c => cats.includes(c))
            && (!witnessIds.size || (isSelected(p.digit_1) && isSelected(p.digit_2)))
        );
        const catPairs = scopePairs.filter(p => !catIds.size || pairCats(p).some(c => catIds.has(c)));
        const catTypeCounts = countBy(catPairs, typeOf);

        const bars = Object.entries(countBy(scopePairs, typeOf)).map(([type, total]) => ({
            key: +type,
            total,
            part: catTypeCounts[type] ?? 0,
            label: typeIcon(type),
            title: barTitle(total, catTypeCounts[type] ?? 0, type)
        }));

        return {
            catCounts: countBy(scopePairs, pairCats),
            bars,
            filtered: catPairs.filter(p => !typeIds.size || typeIds.has(p.similarityType))
        };
    }

    /** Map<imgId, cluster rank>, biggest clusters first */
    const rankByCluster = pairList => new Map(
        connectedComponents(pairList)
            .sort((a, b) => b.length - a.length)
            .flatMap((members, rank) => members.map(imgId => [imgId, rank]))
    );

    /** sorts pairs by cluster (if clusterRank is given), then by document order; left image comes first in the documents */
    function sortPairs(pairList, images, documentNodes, clusterRank) {
        const docRank = new Map(documentNodes.map(([id], i) => [id, i]));

        return pairList
            .map(pair => {
                const [left, right] = [pair.id_1, pair.id_2]
                    .map(id => images.get(id))
                    .map(img => ({img, pos: position(docRank, img)}))
                    .sort((a, b) => compareKeys(a.pos, b.pos));
                const docKey = [...left.pos, ...right.pos];
                return {p: pair, l: left.img, r: right.img, key: clusterRank ? [clusterRank.get(pair.id_1), ...docKey] : docKey};
            })
            .sort((a, b) => compareKeys(a.key, b.key));
    }

    /** `swapped`: the modal was opened from the right image, which is the query until the next navigation */
    let modalOpen = $state(false), modalIndex = $state(0), swapped = $state(false);
    const openModal = (i, fromRight) => [modalIndex, swapped, modalOpen] = [offset + i, fromRight, true];
    const onNavigate = ({index}) => {
        swapped = false;
        pager.handlePageUpdate(Math.floor(index / pageSize) + 1);
    };

    let availableCats = $derived($witnessFilter.size === 2 ? [UNCAT, ...CATS] : CATS);
    $effect(() => {
        if (!availableCats.includes(UNCAT) && $categoryFilter.has(UNCAT)) toggle(categoryFilter, UNCAT);
    });

    let {catCounts, bars, filtered} = $derived(filterPairs(pairs, witOfDigit, availableCats, $witnessFilter, $categoryFilter, $typeFilter));
    /** clusters use every categorized pair, so that display filters do not split them; uncategorized pairs (2 witnesses) keep document order */
    let clusterRank = $derived(availableCats.includes(UNCAT) ? null : rankByCluster(pairs.filter(p => pairCats(p).some(c => CATS.includes(c)))));
    let sorted = $derived(sortPairs(filtered, $imageNodes, $sortedDocumentNodes, clusterRank));

    let offset = $derived(($currentPage - 1) * pageSize);
    let pagePairs = $derived(sorted.slice(offset, offset + pageSize));
</script>

<div class="level-left is-flex is-justify-content-space-between">
    <div class="mr-3" style="width: 30rem">
        <InputDropdown
            multiple={true}
            start={[...$witnessFilter]}
            placeholder={i18n("witnesses", t)}
            lightDisplay={true}
            choicesItems={witnesses.map(w => ({value: w.id, label: shorten(w.title), prefix: `${colorDot(w.color)} #${w.id}`, prefixType: "text"}))}
            onupdatevalues={setWitnesses}
        />
    </div>
    <div class="is-flex is-align-items-center" style="gap: 2rem;">
        <HistogramFilter {bars} selected={$typeFilter} toggle={type => toggle(typeFilter, type)}/>
        <CategoryFilter categories={availableCats.filter(c => catCounts[c])} counts={catCounts} selected={$categoryFilter} toggle={c => toggle(categoryFilter, c)}/>
    </div>
</div>

<Pagination store={pager} nbOfItems={filtered.length}/>

{#if !filtered.length}
    <p class="has-text-grey is-size-7">{i18n("noPair", t)}</p>
{/if}

<div class="grid is-gap-2" style="--bulma-grid-column-min: 20rem">
    {#each pagePairs as {p, l, r}, i (p)}
        <div class="cell box p-2 mb-0">
            <div class="is-flex is-justify-content-center is-gap-1">
                {#each [l, r] as img, k}
                    <RegionCard
                        item={img}
                        height={96}
                        selectable={false}
                        onopenmodal={() => openModal(i, !!k)}
                    />
                {/each}
            </div>
            <div class="is-flex is-align-items-center is-justify-content-space-between mt-2">
                <div class="is-flex is-align-items-center is-gap-1 is-size-7">
                    <span class="icon-text">
                        {@html typeIcon(p.similarityType)}
                        <span>{typeInfo[p.similarityType].title}</span>
                    </span>
                    <span class="tag ml-4 mb-0">{p.score?.toFixed(2) ?? "–"}</span>
                </div>
                <PairCategoryToolbar qImg={p.id_1} sImg={p.id_2}
                                     category={p.category || null}
                                     isSelectedByUser={p.userMatch}
                                     similarityType={p.similarityType}
                                     onChange={category => patchPairs([{img_1: p.id_1, img_2: p.id_2, category}])}/>
            </div>
        </div>
    {/each}
</div>

<RegionModal
    items={sorted.map(({l, r}, i) => swapped && i === modalIndex ? r : l)}
    bind:currentIndex={modalIndex}
    bind:open={modalOpen}
    onmodalnavigate={onNavigate}
>
    {#snippet children({ item, index })}

            {@const {l, r} = sorted[index] ?? {}}
            <RegionTabs {item} comparison={l && {qImg: (swapped ? r : l).id, sImg: (swapped ? l : r).id}} activeTab="similarity"/>

    {/snippet}
</RegionModal>
