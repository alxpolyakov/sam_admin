<template>
  <div>
    <span
        class="truncated-string"
        @mouseover="showTooltip"
        @mouseleave="hideTooltip"
        @mousemove="updateTooltipPosition"
    >
      {{ truncatedString }}
    </span>
    <div
        v-if="tooltipVisible && shouldShowTooltip"
        class="custom-tooltip"
        :style="{ top: tooltipY + 'px', left: tooltipX + 'px' }"
    >
      {{ fullString }}
    </div>
  </div>
</template>

<script>
export default {
  name: 'TruncatedText',
  props: {
    fullString: {
      type: String,
      required: true,
    },
    maxLength: {
      type: Number,
      default: 10,
    },
  },
  data() {
    return {
      tooltipVisible: false,
      tooltipX: 0,
      tooltipY: 0,
    };
  },
  computed: {
    truncatedString() {
      return this.fullString.length > this.maxLength
          ? this.fullString.slice(0, this.maxLength) + '...'
          : this.fullString;
    },
    shouldShowTooltip() {
      return this.fullString.length > this.maxLength;
    },
  },
  methods: {
    showTooltip() {
      if (this.shouldShowTooltip) {
        this.tooltipVisible = true;
      }
    },
    hideTooltip() {
      this.tooltipVisible = false;
    },
    updateTooltipPosition(event) {
      if (this.shouldShowTooltip) {
        this.tooltipX = event.clientX + 10;
        this.tooltipY = event.clientY + 10;
      }
    },
  },
};
</script>

<style>
.truncated-string {
  cursor: pointer;
  position: relative;
  display: inline-block;
}

.custom-tooltip {
  position: fixed;
  background: #434343;
  color: #fff;
  padding: 8px 12px;
  border-radius: 4px;
  font-size: 12px;
  z-index: 1000;
  pointer-events: none;
  white-space: nowrap;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}
</style>