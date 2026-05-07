import type { EditTask } from '../views/edit/index'
import FRIEN_URL from '@/assets/Frieren.webp'
import HIMEL_URL from '@/assets/Himmel.webp'
import FRIEN_ANDIMEL_URL from '@/assets/Frieren_and_Himmel.webp'
export const mockEditTaskData: EditTask[] = [
  {
    id: 1,
    date: '2026/3/11 13:14:00',
    taskType: 'single',
    name: 'Frieren',
    model: 'Max',
    image1: FRIEN_URL,
    image2: HIMEL_URL,
    result: FRIEN_ANDIMEL_URL,
    resultHeatmap: FRIEN_ANDIMEL_URL,
    status: 2,
  },
  {
    id: 2,
    date: '2026/3/10 15:20:00',
    taskType: 'single',
    name: 'Himmel',
    model: 'Full-Detection',
    image1: FRIEN_URL,
    image2: HIMEL_URL,
    result: FRIEN_ANDIMEL_URL,
    resultHeatmap: FRIEN_ANDIMEL_URL,
    status: 2,
  },
  {
    id: 3,
    date: '2026/3/10 11:14:00',
    taskType: 'single',
    name: 'Frieren and Himmel',
    model: 'Lite',
    image1: FRIEN_URL,
    image2: HIMEL_URL,
    result: FRIEN_ANDIMEL_URL,
    resultHeatmap: FRIEN_ANDIMEL_URL,
    status: 2,
  },
]
