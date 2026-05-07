import { reactive } from 'vue'

export const authForm = reactive({
  'sign-in': {
    email: 'email',
    password: 'password',
  },
  'sign-up': {
    username: 'username',
    email: 'email',
    password: 'password',
    confirmPassword: 'confirm-password',
    avatarLink: 'avatar',
  },
})
