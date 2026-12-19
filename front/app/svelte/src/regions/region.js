import RegionView from "./RegionView.svelte";
import { mount } from "svelte";

const RegionApp = mount(RegionView, {
    target: document.getElementById("region-view"),
    props: {
        imgRef,  // eslint-disable-line
    }
});

export default RegionApp;
