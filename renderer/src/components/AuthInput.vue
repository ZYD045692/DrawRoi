<template>
  <div class="auth-input-container">
    <div class="auth-input-wrapper">
      <input :type="showPassword ? 'text' : type" :placeholder="placeholder" class="auth-input" :value="modelValue"
        :autocomplete="type === 'password' ? 'current-password' : 'off'" @input="handleInput" />
    </div>
    <div v-if="quickSelectOptions && quickSelectOptions.length > 0" class="auth-input-quick-select">
      <button v-for="(option, index) in quickSelectOptions" :key="index" class="quick-select-button"
        @click="selectOption(option)">
        {{ option }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';

const props = defineProps({
  label: {
    type: String,
    required: true
  },
  placeholder: {
    type: String,
    default: ''
  },
  type: {
    type: String,
    default: 'text'
  },
  modelValue: {
    type: String,
    default: ''
  },
  quickSelectOptions: {
    type: Array as () => string[],
    default: () => []
  }
});

const emit = defineEmits(['update:modelValue']);

const showPassword = ref(false);

function handleInput(event: Event) {
  const target = event.target as HTMLInputElement;
  emit('update:modelValue', target.value);
}

function selectOption(option: string) {
  emit('update:modelValue', option);
}
</script>

<style scoped>
.auth-input-container {
  width: 100%;
  margin-bottom: 20px;
}

.auth-input-wrapper {
  position: relative;
  width: 100%;
}

.auth-input {
  width: 100%;
  padding: 12px 16px;
  border: 2px solid rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  font-size: 16px;
  transition: all 0.3s ease;
}

.auth-input:focus {
  outline: none;
  border-color: rgba(255, 255, 255, 0.5);
  background: rgba(255, 255, 255, 0.15);
}

.auth-input::placeholder {
  color: rgba(255, 255, 255, 0.5);
}

.auth-input-actions {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
}

.auth-input-toggle {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 16px;
  color: rgba(255, 255, 255, 0.7);
  transition: color 0.3s ease;
}

.auth-input-toggle:hover {
  color: white;
}

.auth-input-quick-select {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}

.quick-select-button {
  padding: 6px 12px;
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.quick-select-button:hover {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.5);
}
</style>
