<script>
    import { csrfToken, appName } from "../../constants";
    import { RegionItem, isSameWitness } from "../types.js";
    import PairCategoryToolbar from "./PairCategoryToolbar.svelte";
    import { getContext } from "svelte";

    import {i18n, shorten, showMessage} from "../../utils.svelte.js";
    import {similarityStore} from "./similarityStore.js";
    import RegionCard from "../RegionCard.svelte";
    import RegionModal from "../modal/RegionModal.svelte";
    import RegionTabs from "../modal/RegionTabs.svelte";

    const {comparedRegions} = similarityStore;

    /** @typedef {import("../types.js").RegionItemType} RegionItemType */
    /** @typedef {import("./types.js").SimilarityPairType} SimilarityPairType */

    ////////////////////////////////////////////

    const windowUrl = new URL(window.location.href)
    const baseUrl = windowUrl.origin;

    /**
     * @typedef {Object} Props
     * @property {string} qImg
     * @property {string} sImg
     * @property {number} sRegions - TO DELETE
     * @property {number} [score]
     * @property {number|null} [category]
     * @property {number|null[]} [users]
     * @property {number} similarityType
     * @property {string} similarityHash
     * @property {number} [index]
     * @property {boolean} [isInModal]
     * @property {boolean} [downloadable]
     */

    /** @type {Props} */
    let {
        qImg,
        sImg,
        sRegions,
        score = 0,
        category = null,
        users = [],
        similarityType,
        similarityHash,
        index = 0,
        isInModal = false,
        downloadable = isInModal
    } = $props();

    const setModalAnchor = getContext("setModalAnchor");
    const compareWith = getContext("compareWith");

    ////////////////////////////////////////////

    const t = {
        deletePair: {
            en: "Delete pair",
            fr: "Supprimer la paire"
        },
        confirmDelete: {
            en: "Do you confirm this pair should be deleted?",
            fr: "Confirmez-vous que cette paire doit être supprimée ?"
        },
        setAnchor: {
            en: "Explore this region's matches",
            fr: "Explorer les correspondances de cette région"
        },
        sameWitness: {
            en: "Extracted from same witness as query region",
            fr: "Extrait du même témoin que la région requête"
        },
        compare: {
            en: "Compare with query region",
            fr: "Comparer avec la région requête"
        },
    };

    const sImgItem = RegionItem.fromImg(sImg);
    const qImgItem = RegionItem.fromImg(qImg);
    const sameWitness = isSameWitness(qImg, sImg)

    let modalOpen = $state(false);
    let modalIndex = $state(0);
    function handleOpenModal(_index) {
        console.log("handleOpenModal._index", _index)
        modalIndex = _index ?? 0;
        modalOpen = true;
    }

    function toTitledRegion() {
        const regionData = $comparedRegions[`wit${sImgItem.witnessId}_${sImgItem.digitType}${sImgItem.digitId}_anno${sRegions}`];
        const baseTitle = regionData
            ? shorten(regionData.title.replace(/^[^|]+/, ""))
            : `${i18n("Witness")} #${sImgItem.witnessId}`;
        sImgItem.title = `${baseTitle}<br/>Page ${sImgItem.canvasNb}`;
        if (score) {
            sImgItem.title += `<br/><b>Score: ${score}</b>`;
        }
        return sImgItem;
    }
    const item = toTitledRegion();

    // // format the current SimilarRegion to send to the backend
    // const toRegionPair = (currentUsers) => ({
    //     img_1: qImg,
    //     img_2: sImg,
    //     regions_id_1: qRegions,
    //     regions_id_2: sRegions,
    //     score: score,
    //     category: selectedCategory,
    //     category_x: currentUsers,
    //     similarity_type: similarityType,
    //     similarity_hash: similarityHash
    // })

    /** @type {(e: Event) => void} */
    async function deletePair(e) {
        e.stopPropagation();
        const confirmed = await showMessage(
            i18n("confirmDelete", t), i18n("confirm"), true
        );
        if (!confirmed) return;
        try {
            const response = await fetch(`${baseUrl}/${appName}/similarity/delete-pair`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },
                body: JSON.stringify({ q_img: qImg, s_img: sImg })
            });
            if (!response.ok) {
                console.error("Error: Network response was not ok");
                return;
            }
            similarityStore.triggerRefresh();
        } catch (error) {
            console.error("Error:", error);
        }
    }
</script>

<div class="cell" style="background-color: red;">
    { index }
    <RegionCard
        {item}
        height={140}
        selectable={false}
        copyable={true}
        isSquare={false}
        {isInModal}
        {index}
        {downloadable}
        borderColor={sameWitness ? "var(--contrasted)" : null}
        borderWidth={3}
        onopenmodal={handleOpenModal}
        title={sameWitness ? i18n('sameWitness', t) : null}
    >
        {#snippet actions()}

            {#if isInModal}
                {#if compareWith}
                    <button class="button tag p-0 has-text-link" onclick={(e) => { e.stopPropagation(); compareWith(sImg) }}
                        title={i18n("compare", t)}>
                        <i class="fa-solid fa-code-compare"></i>
                    </button>
                {/if}
                <button class="button tag mb-1" onclick={deletePair}
                        title="{i18n('deletePair', t)}">
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
                        <path stroke="#ff6685" fill="none" stroke-width="2" d="M18 6L17.1991 18.0129C17.129 19.065 17.0939 19.5911 16.8667 19.99C16.6666 20.3412 16.3648 20.6235 16.0011 20.7998C15.588 21 15.0607 21 14.0062 21H9.99377C8.93927 21 8.41202 21 7.99889 20.7998C7.63517 20.6235 7.33339 20.3412 7.13332 19.99C6.90607 19.5911 6.871 19.065 6.80086 18.0129L6 6M4 6H20M16 6L15.7294 5.18807C15.4671 4.40125 15.3359 4.00784 15.0927 3.71698C14.8779 3.46013 14.6021 3.26132 14.2905 3.13878C13.9376 3 13.523 3 12.6936 3H11.3064C10.477 3 10.0624 3 9.70951 3.13878C9.39792 3.26132 9.12208 3.46013 8.90729 3.71698C8.66405 4.00784 8.53292 4.40125 8.27064 5.18807L8 6"/>
                    </svg>
                </button>
                <button class="button tag p-0" onclick={(e) => { e.stopPropagation(); setModalAnchor(item) }}
                        title="{i18n('setAnchor', t)}">
                    <i class="fa-solid fa-anchor"></i>
                </button>
            {/if}

        {/snippet}
    </RegionCard>
    <PairCategoryToolbar {qImg} {sImg} {category} {users} {similarityType} {similarityHash}/>
</div>

{#if !isInModal}
    <RegionModal
        items={[item]}
        bind:currentIndex={modalIndex}
        bind:open={modalOpen}
    >
        {#snippet children({ item })}
            <!-- note: in comparison, `qImg` and `sImg` are invered so that the clicked image is displayed on the left. -->
            <RegionTabs
                item={item}
                comparison={{ qImg: sImg, sImg: qImg }}
                activeTab="similarity"
            />
        {/snippet}
    </RegionModal>
{/if}
