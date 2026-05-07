import type { EditTask, BatchEditTask } from '@/api/model/editTaskModel'

import FRIEN_URL from '@/assets/Frieren.webp'
import HIMEL_URL from '@/assets/Himmel.webp'
import FRIEN_ANDIMEL_URL from '@/assets/Frieren_and_Himmel.webp'

export const mockTaskHistoryData: (EditTask | BatchEditTask)[] = [
  {
    id: 1,
    name: 'batch_inspection_20231027',
    taskType: 'batch',
    date: '2023-10-27 14:30',
    model: 'Max-V2',
    status: 2,
    count: 128,
    details: Array.from({ length: 128 }).map((_, i) => ({
      id: i + 1,
      date: '2023-10-27 14:30',
      name: `record_${i + 1}.png`,
      image1: FRIEN_URL,
      image2: HIMEL_URL,
      result: FRIEN_ANDIMEL_URL,
      resultHeatmap: FRIEN_ANDIMEL_URL,
      status: 1,
    })),
  },
  {
    id: 2,
    name: 'industrial_site_001',
    taskType: 'single',
    date: '2023-10-26 12:05',
    model: 'Pro-X',
    status: 2,
    image1: FRIEN_URL,
    image2: HIMEL_URL,
    result: FRIEN_ANDIMEL_URL,
    resultHeatmap: FRIEN_ANDIMEL_URL,
  },
  {
    id: 3,
    name: 'terrain_analysis_zip',
    taskType: 'batch',
    date: '2023-10-25 09:15',
    model: 'Max-V2',
    status: 1,
    count: 100, // 总数对应 100
    // 正确合并两个数组 = 100 条数据
    details: [
      ...Array.from({ length: 50 }).map((_, i) => ({
        id: i + 1,
        date: '2023-10-27 14:30',
        name: `record_${i + 1}.png`,
        image1: FRIEN_URL,
        image2: HIMEL_URL,
        result: FRIEN_ANDIMEL_URL,
        resultHeatmap: FRIEN_ANDIMEL_URL,
        status: 2,
      })),
      ...Array.from({ length: 50 }).map((_, i) => ({
        id: i + 51, // ID 从 51 开始，避免重复
        date: '2023-10-27 14:30',
        name: `record_${i + 51}.png`,
        image1: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400',
        image2: 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400',
        result: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=800',
        resultHeatmap: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=800',
        status: 1,
      })),
    ],
  },
  {
    id: 4,
    name: 'harbor_detect_v2',
    taskType: 'single',
    date: '2023-10-24 16:45',
    model: 'Standard',
    status: 2,
    image1: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400',
    image2: 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400',
    result: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=800',
    resultHeatmap: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=800',
  },
  {
    id: 5,
    name: 'urban_planning_data',
    taskType: 'batch',
    date: '2023-10-20 11:20',
    model: 'Max-V2',
    status: 1,
    count: 200,
  },
  {
    id: 6,
    name: 'satellite_view_06.png',
    taskType: 'single',
    date: '2023-10-18 08:30',
    model: 'Pro-X',
    status: 2,
    image1: 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400',
    image2: 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400',
    result: 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=800',
    resultHeatmap: 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=800',
  },
]
