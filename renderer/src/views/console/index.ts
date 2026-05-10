export const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080'

export type CodeTab = 'curl' | 'python' | 'node'

// ==================== 单图推理 ====================

const singleCurl = (key: string) => `curl -X POST ${BASE_URL}/drawRoi \\
-H 'Api-Key: ${key}' \\
-F 'opt_image=@/path/to/optical.jpg' \\
-F 'sar_image=@/path/to/sar.jpg' \\
-F 'model=Max' \\
-o result.png`

const singlePython = (key: string) => `import requests

response = requests.post(
  '${BASE_URL}/drawRoi',
  headers={'Api-Key': '${key}'},
  files={
    'opt_image': open('optical.jpg', 'rb'),
    'sar_image': open('sar.jpg', 'rb')
  },
  data={'model': 'Max'}
)

if response.status_code == 200:
  with open('result.png', 'wb') as f:
    f.write(response.content)`

const singleNode = (key: string) => `const axios = require('axios');
const fs = require('fs');
const FormData = require('form-data');

const form = new FormData();
form.append('opt_image', fs.createReadStream('optical.jpg'));
form.append('sar_image', fs.createReadStream('sar.jpg'));
form.append('model', 'Max');

axios.post('${BASE_URL}/drawRoi', form, {
  headers: {
    ...form.getHeaders(),
    'Api-Key': '${key}'
  },
  responseType: 'arraybuffer'
}).then(res => {
  fs.writeFileSync('result.png', res.data);
});`

// ==================== 批量推理 ====================

const batchCurl = (key: string) => `curl -X POST ${BASE_URL}/drawRoi \\
-H 'Api-Key: ${key}' \\
-F 'zip_file=@/path/to/images.zip' \\
-F 'model=Max' \\
-o result.zip`

const batchPython = (key: string) => `import requests

response = requests.post(
  '${BASE_URL}/drawRoi',
  headers={'Api-Key': '${key}'},
  files={'zip_file': open('images.zip', 'rb')},
  data={'model': 'Max'}
)

if response.status_code == 200:
  with open('result.zip', 'wb') as f:
    f.write(response.content)`

const batchNode = (key: string) => `const axios = require('axios');
const fs = require('fs');
const FormData = require('form-data');

const form = new FormData();
form.append('zip_file', fs.createReadStream('images.zip'));
form.append('model', 'Max');

axios.post('${BASE_URL}/drawRoi', form, {
  headers: {
    ...form.getHeaders(),
    'Api-Key': '${key}'
  },
  responseType: 'arraybuffer'
}).then(res => {
  fs.writeFileSync('result.zip', res.data);
});`

export function getCodeSnippets(apiKey: string) {
  const key = apiKey || 'YOUR_API_KEY'
  return {
    single: { curl: singleCurl(key), python: singlePython(key), node: singleNode(key) },
    batch: { curl: batchCurl(key), python: batchPython(key), node: batchNode(key) },
  }
}
