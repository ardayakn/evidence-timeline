from verify import timeline


def run(payload):
    manifest = payload['manifest']
    events = timeline(manifest)
    return {'message': 'Manifest zaman çizelgesi oluşturuldu.',
            'metrics': {'Kanıt dosyası': len(events)}, 'findings': [],
            'details': {'timeline': events, 'collected_utc': manifest['collected_utc']},
            'interpretation': 'Bu görünüm manifest metadata bilgisini sıralar. Gerçek dosyaların bütünlüğünü verify.py ile denetleyin. Dosya zamanı işlemi yapan kişiyi kanıtlamaz.'}
