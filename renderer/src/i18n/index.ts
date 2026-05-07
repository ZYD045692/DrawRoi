import { createI18n } from 'vue-i18n'

import en from './en.json'
import zh from './zh-cn.json'
// 默认英文语言
const i18n = createI18n({
  legacy: false,
  locale: 'zh',
  warnHtmlMessage: false,
  messages: { zh, en },
})

export default i18n
