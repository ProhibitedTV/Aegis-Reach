"""Regression: FIRST LIGHT has no native CineGuru insertion graph anymore."""
import zipfile
from native_format import ROOT,read_ele
from max_archive import PASSWORD
from firstlight_cineguru_native_chain import apply, OPENING_CAMERA_NAMES

MAP=ROOT/'Aegis Reach/Files/mapbank/Aegis Reach - First Light.fpm'
CHAIN_CONTROLLER='FIRST LIGHT // CINEGURU NATIVE CHAIN'
CHAIN_SCRIPT=r'aegis_reach\firstlight_cineguru_chain.lua'


def suffix(entity,name,default=0):
    for key,value in entity.items():
        if key.split(':',1)[-1]==name:return value
    return default


class FakeBuild:
    def __init__(self, placements=(), entities=()):
        self.placements = [{'name': name} for name in placements]
        self.entities = [{'101:eleprof.name_s': name} for name in entities]
        self.added = []

    def add(self, *args, **kwargs):
        self.added.append((args, kwargs))


def check_builder():
    clean = FakeBuild(['FL CG MIRA SIGNAL'], ['FL CG MIRA SIGNAL'])
    report = apply(clean)
    assert report['compatibility_only'] and not report['native_chain']
    assert report['camera_count'] == 0 and report['link_ids'] == []
    assert len(clean.added) == 1 and clean.added[0][0][1] == CHAIN_CONTROLLER
    for placements, entities in (
        (OPENING_CAMERA_NAMES[:1], ()),
        (OPENING_CAMERA_NAMES, OPENING_CAMERA_NAMES),
        ((), ('FL CG ARRIVAL UNEXPECTED',)),
    ):
        dirty = FakeBuild(placements, entities)
        try:
            apply(dirty)
        except RuntimeError as exc:
            assert 'survived hard replacement' in str(exc), exc
        else:
            raise AssertionError('legacy opening graph accepted')
        assert not dirty.added, 'controller added before validation'


def main():
    check_builder()
    runtime = (ROOT/'Aegis Reach/Files/scriptbank/aegis_reach/firstlight_cineguru_chain.lua').read_text()
    for forbidden in ('CG_ProcessCamera', 'CG_ActivateCamera', 'CG_IsCamera', 'CG_GetCamera', 'pairs(g_Entity)', 'FL CG ARRIVAL '):
        assert forbidden not in runtime, forbidden
    assert 'Intentionally inert' in runtime
    assert MAP.is_file(),MAP
    with zipfile.ZipFile(MAP) as archive:
        archive.setpassword(PASSWORD);_,entities=read_ele(archive.read('map.ele'))
    opening=[e for e in entities if str(suffix(e,'eleprof.name_s','')).startswith('FL CG ARRIVAL ')]
    assert not opening,[str(suffix(e,'eleprof.name_s','')) for e in opening]
    # The old graph controller may remain as an inert compatibility marker for build
    # tooling, but with zero ARRIVAL camera entities there is no native relationship
    # graph capable of driving the insertion.
    controller=[e for e in entities if str(suffix(e,'eleprof.name_s',''))==CHAIN_CONTROLLER]
    assert len(controller)==1,len(controller)
    script=str(suffix(controller[0],'eleprof.aimain_s','')).replace('/','\\').lower()
    assert script==CHAIN_SCRIPT.lower(),script
    print('FIRST LIGHT // CINEGURU INSERTION REMOVAL PASS')
    print('0 ARRIVAL camera entities exist in encrypted map.ele; the compatibility graph controller is inert; partial and full legacy graphs are rejected.')

if __name__=='__main__':main()
