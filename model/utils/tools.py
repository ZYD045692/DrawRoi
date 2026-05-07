import numpy as np
from PIL import Image


def is_image_file(filename):
    return any(filename.endswith(extension) for extension in [".png", ".jpg", ".jpeg"])


def load_img(filepath):
    img = Image.open(filepath).convert('RGB')
    img = img.resize((256, 256), Image.BICUBIC)
    # img = np.array(img)
    # img = np.transpose(img, (2, 0, 1))
    return img


def save_img(image_tensor, filename):
    image_numpy = image_tensor.float().numpy()
    image_numpy = (np.transpose(image_numpy, (1, 2, 0)) + 1) / 2.0 * 255.0
    image_numpy = image_numpy.clip(0, 255)
    image_numpy = image_numpy.astype(np.uint8)
    image_pil = Image.fromarray(image_numpy)
    image_pil.save(filename)
    print("Image saved as {}".format(filename))
    
import subprocess

def get_gpu_info():
    # 执行nvidia-smi命令并捕获输出
    result = subprocess.run(['nvidia-smi'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # 解码输出为字符串
    result_str = result.stdout.decode('utf-8').split('\n')

    
    try:
        result_str = [x for x in result_str if 'MiB' in x][0].split('|')
        allocated_memory,total_memory = [x for x in result_str if 'MiB' in x][0].split('/')
        allocated_memory = int(allocated_memory.replace("MiB",'').strip())/1024
        total_memory = int(total_memory.replace("MiB",'').strip())/1024
        return allocated_memory,total_memory
        
    except:
        return 0,0