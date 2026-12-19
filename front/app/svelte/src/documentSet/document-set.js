import { mount } from "svelte";

import DocumentSetView from "./DocumentSetView.svelte";

const documentSetApp = mount(DocumentSetView, {
    target: document.getElementById("document-set"),
    props: {
        docSet,  // eslint-disable-line
        modelName,  // eslint-disable-line
    }
});

export default documentSetApp;
