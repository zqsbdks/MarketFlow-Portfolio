<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowRight, Eye, EyeOff, LockKeyhole, Store } from '@lucide/vue'

import { getErrorMessage } from '../api/http'
import { language } from '../i18n'
import { useAuthStore } from '../stores/auth'
import LanguageSwitcher from '../components/LanguageSwitcher.vue'
import ThemeSwitcher from '../components/ThemeSwitcher.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const isDemoMode = import.meta.env.VITE_DEMO_MODE === 'true'
const employeeNo = ref('')
const password = ref('')
const showPassword = ref(false)
const loading = ref(false)
const error = ref('')

async function loginAsDemo(empNo: string) {
  employeeNo.value = empNo
  password.value = 'MarketFlow2026!'
  await submit()
}

async function submit() {
  error.value = ''
  loading.value = true
  try {
    const employee = await auth.signIn(employeeNo.value.trim(), password.value)
    if (employee.must_change_password) {
      await router.push('/change-password')
    } else {
      const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/dashboard'
      await router.push(redirect)
    }
  } catch (reason) {
    error.value = getErrorMessage(reason)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="login-page">
    <section class="login-story">
      <div class="login-brand"><Store :size="24" /><strong>MarketFlow</strong></div>
      <div class="story-copy">
        <p class="eyebrow light">RETAIL OPERATING SYSTEM / 01</p>
        <h1>掌控门店<br /><em>每一次流动</em></h1>
        <p>销售、商品、部门与团队，在同一个实时经营界面中保持清晰。</p>
      </div>
    </section>

    <section class="login-form-side">
      <div class="login-preferences"><LanguageSwitcher /><ThemeSwitcher /></div>
      <form class="login-card" @submit.prevent="submit">
        <div class="mobile-login-brand"><Store :size="22" /><strong>MarketFlow</strong></div>
        <p class="eyebrow">SECURE ACCESS</p>
        <h2>登录工作台</h2>
        <p class="form-intro">使用门店分配的员工凭据继续。</p>

        <label>
          <span>员工编号</span>
          <input v-model="employeeNo" autocomplete="username" placeholder="例如 E00001" required />
        </label>
        <label>
          <span>登录密码</span>
          <div class="password-input">
            <LockKeyhole :size="18" />
            <input
              v-model="password"
              :type="showPassword ? 'text' : 'password'"
              autocomplete="current-password"
              placeholder="请输入密码"
              required
            />
            <button type="button" @click="showPassword = !showPassword">
              <EyeOff v-if="showPassword" :size="18" />
              <Eye v-else :size="18" />
            </button>
          </div>
        </label>

        <p v-if="error" class="form-error">{{ error }}</p>
        <button class="primary-button login-submit" type="submit" :disabled="loading">
          <span>{{ loading ? '正在验证…' : '进入经营台' }}</span>
          <ArrowRight :size="18" />
        </button>

        <div v-if="isDemoMode" class="demo-quick-box">
          <p class="demo-quick-title">
            {{
              language === 'ja'
                ? 'ポートフォリオ体験用デモ（ワンクリックログイン）'
                : language === 'en'
                  ? 'Portfolio Live Demo (One-Click Sign In)'
                  : '作品集在线演示（一键免填体验）'
            }}
          </p>
          <div class="demo-quick-actions">
            <button
              type="button"
              class="secondary-button demo-quick-btn"
              :disabled="loading"
              @click="loginAsDemo('E00001')"
            >
              {{
                language === 'ja'
                  ? '店長で体験（E00001・高円寺店）'
                  : language === 'en'
                    ? 'Store Manager (E00001)'
                    : '店长体验（E00001・高圆寺店）'
              }}
            </button>
            <button
              type="button"
              class="secondary-button demo-quick-btn"
              :disabled="loading"
              @click="loginAsDemo('E00010')"
            >
              {{
                language === 'ja'
                  ? '本部で体験（E00010・全30店舗閲覧）'
                  : language === 'en'
                    ? 'Headquarters (E00010 · 30 Stores)'
                    : '总部体验（E00010・全30门店）'
              }}
            </button>
          </div>
          <p class="demo-quick-note">
            {{
              language === 'ja'
                ? '※ 模擬データ環境（共通パスワード: MarketFlow2026!）'
                : language === 'en'
                  ? '* Simulated dataset (shared demo password: MarketFlow2026!)'
                  : '※ 模拟数据演示环境（通用密码：MarketFlow2026!）'
            }}
          </p>
        </div>

        <p class="security-note">账号由店长统一创建。如无法登录，请联系门店管理员。</p>
      </form>
    </section>
  </main>
</template>

<style scoped>
.demo-quick-box {
  margin-top: 14px;
  padding: 12px 14px;
  border-radius: 12px;
  border: 1px dashed rgba(31, 157, 106, 0.55);
  background: rgba(31, 157, 106, 0.08);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.demo-quick-title {
  margin: 0;
  font-size: 13px;
  font-weight: 700;
}
.demo-quick-actions {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.demo-quick-btn {
  width: 100%;
  justify-content: center;
  font-size: 13px;
  padding: 8px 12px;
}
.demo-quick-note {
  margin: 0;
  font-size: 11.5px;
  opacity: 0.78;
}
</style>
