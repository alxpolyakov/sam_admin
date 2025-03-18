<template>
  <span
      class="truncated-string"
      :data-tippy-content="fullString"
      :class="{ 'has-tooltip': shouldShowTooltip }"
  >
    {{ truncatedString }}
  </span>
</template>

<script>
import tippy from 'tippy.js';
import 'tippy.js/dist/tippy.css';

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
  mounted() {
    tippy('.has-tooltip', {
      placement: 'right', // Позиция тултипа
      arrow: true, // Стрелка у тултипа
      delay: [5, 5], // Задержка появления (500 мс) и исчезновения (0 мс)
      duration: 5, // Плавное появление/исчезновение
      appendTo: document.body, // Привязка тултипа к body
    });
  },
};
</script>

<style>
.truncated-string {
  cursor: pointer;
  position: relative;
  display: inline-block;
}
</style>