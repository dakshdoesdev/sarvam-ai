"""Compare returned context, with no language model or network."""
import tempfile
from memory import Memory


def compare(events):
    with tempfile.TemporaryDirectory() as folder:
        db = Memory(folder + '/demo.sqlite')
        log = []
        for version, level in enumerate(events):
            log.append(level)
            db.change('demo', version, 'confirm', level, reason='Synthetic request')
        current = db.current('demo')
        return {'off': [], 'append-only': log, 'versioned': [current] if current else []}


if __name__ == '__main__':
    for scenario in (['basics'], ['basics', 'advanced'], ['advanced', 'basics']):
        print(scenario, compare(scenario))
