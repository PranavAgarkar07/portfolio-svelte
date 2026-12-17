<script lang="ts">
    import type { HTMLAttributes } from 'svelte/elements';

    type Variant = 'text' | 'card' | 'circle' | 'pill' | 'rect';

    type Props = {
        variant?: Variant;
        width?: string;
        height?: string;
        count?: number;
        animated?: boolean;
        class?: string;
        style?: string;
    } & HTMLAttributes<HTMLElement>;

    let {
        variant = 'text',
        width,
        height,
        count = 1,
        animated = true,
        class: className = '',
        style = '',
        ...rest
    }: Props = $props();

    let items = $derived(Array.from({ length: count }));
    let isInline = $derived(
        Boolean(width && count === 1 && !width.trim().endsWith('%')),
    );

    function resolveDimensions(i: number): string {
        const defaultWidth =
            variant === 'circle'
                ? '40px'
                : count > 1 && i === count - 1
                  ? '62%'
                  : '100%';
        const resolvedWidth = width || defaultWidth;
        const resolvedHeight =
            height || (variant === 'circle' ? resolvedWidth : '');
        return [
            `width: ${resolvedWidth}`,
            resolvedHeight ? `height: ${resolvedHeight}` : '',
            animated && count > 1 ? `animation-delay: ${i * 75}ms` : '',
            style,
        ]
            .filter(Boolean)
            .join('; ');
    }
</script>

<div
    class="skeleton-group{className ? ' ' + className : ''}"
    class:is-inline={isInline}
    aria-hidden="true"
    {...rest}
>
    {#each items as _, i}
        <div
            class="skeleton skeleton-{variant}"
            class:is-static={!animated}
            style={resolveDimensions(i)}
        ></div>
    {/each}
</div>

<style lang="scss">
	@use '../../../styles' as *;

	.skeleton-group {
		display: flex;
		flex-direction: column;
		gap: 0.55rem;
		width: 100%;

		&.is-inline {
			width: auto;
			display: inline-flex;
		}
	}

	.skeleton {
		position: relative;
		overflow: hidden;
		height: 0.7rem;
		background-color: #161b24;
		border-radius: 0;
		animation: skeleton-breathe 1.8s ease-in-out infinite;

		&::after {
			content: "";
			position: absolute;
			inset: 0;
			pointer-events: none;
			background: linear-gradient(
				105deg,
				transparent 18%,
				rgba(255, 255, 255, 0.06) 38%,
				rgba(255, 255, 255, 0.16) 50%,
				rgba(255, 255, 255, 0.06) 62%,
				transparent 82%
			);
			transform: translate3d(-100%, 0, 0);
			animation: shimmer-wave 1.35s cubic-bezier(0.4, 0, 0.2, 1) infinite;
			will-change: transform;
		}

		&.is-static {
			animation: none;

			&::after {
				animation: none;
				display: none;
			}
		}

		&.skeleton-text {
			height: 0.7rem;
			border-radius: 0;
		}

		&.skeleton-rect {
			height: 48px;
			border-radius: 0;
		}

		&.skeleton-card {
			height: 120px;
			border-radius: 0;
		}

		&.skeleton-circle {
			height: 40px;
			border-radius: 0;
			flex-shrink: 0;
		}

		&.skeleton-pill {
			height: 22px;
			border-radius: 0;
		}

		&.w-25 { width: 25%; }
		&.w-50 { width: 50%; }
		&.w-75 { width: 75%; }
		&.w-80 { width: 80%; }
		&.w-100 { width: 100%; }
	}

	@keyframes shimmer-wave {
		0% { transform: translate3d(-100%, 0, 0); }
		100% { transform: translate3d(100%, 0, 0); }
	}

	@keyframes skeleton-breathe {
		0%, 100% { opacity: 1; }
		50% { opacity: 0.76; }
	}

	:global(body.light-mode) .skeleton {
		background-color: #e4e7ee;

		&::after {
			background: linear-gradient(
				105deg,
				transparent 18%,
				rgba(255, 255, 255, 0.32) 38%,
				rgba(255, 255, 255, 0.78) 50%,
				rgba(255, 255, 255, 0.32) 62%,
				transparent 82%
			);
		}
	}

	@media (prefers-reduced-motion: reduce) {
		.skeleton {
			animation: none;

			&::after {
				animation: none;
				display: none;
			}
		}
	}
</style>
