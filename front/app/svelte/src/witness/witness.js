import WitnessView from "./WitnessView.svelte";
import { mount } from "svelte";

// if we set a default value, then the props defined in the Django template won't be passed to the Svelte instance/
const WitnessApp = mount(WitnessView, {
    target: document.getElementById("witness-view"),
    props: {
        viewTitle,  // eslint-disable-line
        editUrl,  // eslint-disable-line
        witness,  // eslint-disable-line
        isValidated,  // eslint-disable-line
    }
});

export default WitnessApp;
