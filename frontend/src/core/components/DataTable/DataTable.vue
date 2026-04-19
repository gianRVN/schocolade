<template>
  <table class="w-full text-sm">
    <thead>
      <tr class="border-b border-slate-100">
        <th
          v-for="(col, i) in columns" :key="col.key"
          class="px-4 py-3 text-xs font-semibold uppercase tracking-wider"
          :class="[col.align === 'left' || i === 0 ? 'text-left' : 'text-center', col.headerClass ?? 'text-slate-400']"
        >{{ col.label }}</th>
        <th v-if="$slots.actions" class="px-4 py-3"></th>
      </tr>
    </thead>
    <tbody>
      <template v-for="(row, rowIndex) in rows" :key="rowIndex">
        <tr v-if="row._label" class="border-b border-slate-200 bg-white">
          <td
            :colspan="columns.length + ($slots.actions ? 1 : 0)"
            class="px-5 py-3 font-bold text-sm text-slate-700 uppercase tracking-wide"
            :class="row._labelClass"
          >{{ row._label }}</td>
        </tr>
        <template v-else>
          <tr v-if="rowIndex > 0 && groupSeparator" class="h-0">
            <td :colspan="columns.length + ($slots.actions ? 1 : 0)" class="p-0 border-t-2 border-slate-200"></td>
          </tr>
          <tr class="border-b border-slate-50 hover:bg-slate-50 transition-colors">
            <td
              v-for="(col, i) in columns" :key="col.key"
              class="py-4"
              :class="col.align === 'left' || i === 0 ? 'px-6 text-left' : 'px-4 text-center'"
            >
              <slot :name="`cell-${col.key}`" :row="row" :value="row[col.key]">
                {{ row[col.key] }}
              </slot>
            </td>
            <td v-if="$slots.actions" class="px-4 py-4 text-center">
              <slot name="actions" :row="row" />
            </td>
          </tr>
        </template>
      </template>

      <tr v-if="$slots.footer" class="border-t-2 border-slate-200">
        <slot name="footer" />
      </tr>
    </tbody>
  </table>

  <div v-if="totalPages !== undefined" class="flex items-center justify-between px-6 py-3 border-t border-slate-100">
    <p class="text-xs text-slate-400">
      Summary based on <span class="font-semibold text-slate-600">{{ totalRecords?.toLocaleString() }}</span> records
    </p>
    <div class="flex items-center gap-2 text-xs text-slate-600">
      <button
        @click="emit('update:currentPage', currentPage! - 1)"
        :disabled="currentPage === 1"
        class="p-1 rounded hover:bg-slate-100 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
      >&#8249;</button>
      <span>{{ currentPage }} / {{ Math.max(1, totalPages) }}</span>
      <button
        @click="emit('update:currentPage', currentPage! + 1)"
        :disabled="currentPage! >= totalPages"
        class="p-1 rounded hover:bg-slate-100 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
      >&#8250;</button>
    </div>
  </div>
</template>

<script setup lang="ts">
export type Column = {
  key: string;
  label: string;
  align?: 'left' | 'center';
  headerClass?: string;
};

defineProps<{
  columns: Column[];
  rows: Record<string, any>[];
  groupSeparator?: boolean;
  totalRecords?: number;
  currentPage?: number;
  totalPages?: number;
}>();

const emit = defineEmits<{
  'update:currentPage': [page: number];
}>();
</script>
