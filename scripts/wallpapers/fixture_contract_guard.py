"""Fail closed on v1 fixture declarations the offline compositor cannot honor."""


def validate(manifest):
    if manifest.get('kind') != 'fixture' or manifest.get('production_ready') is not False:
        raise ValueError('Only explicitly non-production fixtures are supported')
    for key in ('runtime_files', 'runtime_package'):
        if key in manifest and manifest[key] != []:
            raise ValueError('Fixture must not declare runtime files')
    if not any(key in manifest for key in ('runtime_files', 'runtime_package')):
        raise ValueError('Fixture requires explicit empty runtime list')
    canvas = manifest['canvas']
    if canvas.get('color_space', 'sRGB') != 'sRGB':
        raise ValueError('Only sRGB fixture composition is supported')
    layers = manifest['layers']
    if not layers or any(type(x.get('z')) is not int for x in layers):
        raise ValueError('Layer z must be an integer')
    ordered = sorted(layers, key=lambda x: x['z'])
    if [x['z'] for x in ordered] != list(range(len(ordered))):
        raise ValueError('Layer z must be contiguous and unique')
    roles = [x.get('role') for x in ordered]
    if len(set(roles)) != len(roles) or not set(roles) <= {'sky', 'terrain_far', 'terrain_near', 'architecture'}:
        raise ValueError('Fixture roles must be known and unique')
    if len(set(x['path'] for x in ordered)) != len(ordered):
        raise ValueError('Fixture source paths must be unique')
    for x in ordered:
        if x.get('blend') != 'source-over':
            raise ValueError('Only explicit source-over blend is supported')
        if x['role'] == 'sky':
            if x['z'] != 0 or x.get('transform') != 'cover-center':
                raise ValueError('Sky must be bottom layer with cover-center transform')
        elif x.get('transform') != 'identity':
            raise ValueError('Scene layers must use native identity transform')


def validate_sky(sprite):
    if sprite.getchannel('A').getextrema() != (255, 255):
        raise ValueError('Sky must be fully opaque')
