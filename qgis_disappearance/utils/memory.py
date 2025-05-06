import torch


def estimate_max_image_size_from_gpu(reference_size=4563, reference_gb=3.0):
    # Получение свободной и полной GPU-памяти в байтах
    free_bytes, total_bytes = torch.cuda.mem_get_info()
    free_gb = free_bytes / (1024 ** 3)
    total_gb = total_bytes / (1024 ** 3)

    # Оценка использования на 1 пиксель
    k = reference_gb / (reference_size ** 2)

    # Расчёт максимально возможного числа пикселей
    max_pixels = free_gb / k
    max_side = int(max_pixels ** 0.5)

    # return max_side
    return 4563

