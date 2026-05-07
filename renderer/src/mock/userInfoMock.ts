import type { UserInfo } from '../api/model/userInfoModel'

// 测试用户信息
export const mockUser: UserInfo = {
  id: '1',
  // name: 'Elon Reeve Musk',
  // firstName: 'Musk',
  // lastName: 'Elon',
  name: '陈佳欣',
  firstName: '陈',
  lastName: '佳欣',
  email: '2214845593@qq.com',
  avatar:
    'https://tse3-mm.cn.bing.net/th/id/OIP-C.zucKDpgzfwH1FVqtXTIMLAHaHa?w=165&h=180&c=7&r=0&o=7&dpr=1.9&pid=1.7&rm=3',
  // 'https://www.bing.com/th/id/OIP.Q5jZ1Zh0e9OyOg2VZ7',
  // '',
}

// 模拟登录用户数据
export const mockLoginUser = (): UserInfo => {
  return mockUser
}
