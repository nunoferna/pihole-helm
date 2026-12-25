"""Verify chart image pins before supplying registry data to Trivy."""
import json
from pathlib import Path
import sys

import yaml


def pinned_images(baseline):
    return {
        'pihole': 'docker.io/pihole/pihole:' + baseline['dockerTag'] + '@' + baseline['digest'],
        'exporter': 'docker.io/ekofr/pihole-exporter:' + baseline['exporterTag'] + '@' + baseline['exporterDigest'],
    }


def verify_images(objects, images):
    allowed = set(images.values())
    seen = set()
    for obj in objects:
        spec = obj['spec'] if obj['kind'] == 'Pod' else obj.get('spec', {})
        if obj['kind'] == 'CronJob':
            spec = spec['jobTemplate']['spec']
        if 'template' in spec:
            spec = spec['template']['spec']
        for field in ('containers', 'initContainers', 'ephemeralContainers'):
            for container in spec.get(field, []):
                image = container['image']
                if image not in allowed:
                    raise ValueError(f"Unexpected image in {obj['metadata']['name']}: {image}")
                seen.add(image)
    if seen != allowed:
        raise ValueError('Security fixture must exercise both pinned images')


if __name__ == '__main__':
    baseline = json.loads(Path('charts/pihole/files/compatibility.json').read_text())
    manifests = Path(sys.argv[1]).rglob('*.yaml')
    objects = (obj for path in manifests for obj in yaml.safe_load_all(path.read_text()) if obj)
    verify_images(objects, pinned_images(baseline))
    print(json.dumps({'ksv0125': {'trusted_registries': ['docker.io']}}))
