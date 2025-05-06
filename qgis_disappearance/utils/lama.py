import subprocess


def run_lama_external(image_path, mask_path, output_path):
    cmd = [
        'simple_lama',
        image_path,
        mask_path,
        '-o', output_path
    ]
    result = subprocess.run(cmd, capture_output=True)
    print(result.stdout.decode())
    print(result.stderr.decode())

