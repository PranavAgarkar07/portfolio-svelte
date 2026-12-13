<script lang="ts">
    import { onMount } from "svelte";

    interface Props {
        text: string;
        delay?: number;
        animateBy?: "words" | "letters";
        direction?: "top" | "bottom";
        class?: string;
    }

    let { text, delay = 20, animateBy = "words", direction = "top", class: className = "" }: Props = $props();

    let inView = $state(true);
    let el: HTMLParagraphElement | undefined = $state();

    onMount(() => {
        if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
            inView = true;
            return;
        }
        inView = true;
    });

    const segments = $derived(
        animateBy === "words" ? text.split(" ") : text.split(""),
    );
</script>

<p bind:this={el} class={className} data-dir={direction} data-step={delay}>
    {#each segments as segment}
        <span class="blur-segment" class:is-visible={inView}>{segment}</span>{animateBy === "words" ? " " : ""}
    {/each}
</p>

<style>
    .blur-segment {
        display: inline;
        opacity: 1;
    }
</style>
