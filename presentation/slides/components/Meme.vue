<!-- Meme image with captions placed in % of the image box.
     captions: [{ text, x, y, w?, size?, align?, dark? }]  (x, y = top-left corner in %) -->
<script setup lang="ts">
defineProps<{
  src: string
  alt?: string
  height?: string
  captions?: { text: string; x: number; y: number; w?: number; size?: string; align?: string; dark?: boolean }[]
}>()
</script>

<template>
  <div class="meme" :style="{ height: height ?? '24rem' }">
    <img :src="src" :alt="alt ?? ''" />
    <div
      v-for="(c, i) in captions ?? []"
      :key="i"
      class="meme-cap"
      :class="{ dark: c.dark }"
      :style="{ left: c.x + '%', top: c.y + '%', width: (c.w ?? 40) + '%', fontSize: c.size ?? '1.3rem', textAlign: (c.align ?? 'center') as any }"
      v-html="c.text"
    />
  </div>
</template>

<style scoped>
.meme { position: relative; display: inline-block; margin: 0 auto; }
.meme img { height: 100%; width: auto; display: block; border-radius: 8px; }
.meme-cap {
  position: absolute;
  font-family: Impact, 'Anton', 'Arial Black', sans-serif;
  font-weight: 700;
  line-height: 1.1;
  color: #fff;
  text-transform: uppercase;
  text-shadow: 0 0 3px #000, 1.5px 1.5px 0 #000, -1.5px -1.5px 0 #000, 1.5px -1.5px 0 #000, -1.5px 1.5px 0 #000;
}
.meme-cap.dark { color: #111; text-shadow: none; text-transform: none; font-family: inherit; }
</style>
