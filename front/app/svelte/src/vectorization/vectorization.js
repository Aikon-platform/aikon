import SvgDisplay from "./SvgDisplay.svelte";
import { mount } from "svelte";

const app = mount(SvgDisplay, {
    target: document.getElementById("editing-tool"),
    props: {
        //appel des variables
        svg,  // eslint-disable-line
        backgroundImage,  // eslint-disable-line
    }
});
export default app;
