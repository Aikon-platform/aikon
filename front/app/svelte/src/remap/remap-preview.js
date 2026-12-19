import RemapPreview from "./RemapPreview.svelte";
import { mount } from "svelte";

export default mount(RemapPreview, {target: document.getElementById("remap-preview")});
