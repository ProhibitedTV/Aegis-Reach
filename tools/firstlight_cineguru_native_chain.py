"""Retain an inert compatibility marker for the retired FIRST LIGHT CineGuru opener.

FIRST LIGHT's insertion is now a hard native replacement owned by
firstlight_opening_native.lua.  The seventeen legacy `FL CG ARRIVAL ...` camera
entities are quarantined by firstlight_opening_director before this pass runs.

For compatibility with older reports/tests we still author the historical chain
controller, but when the hard-replacement state is present it has no camera graph
to activate.  Any surviving ARRIVAL camera is treated as corruption and fails
loudly rather than producing a mixed opening implementation.
"""

OPENING_CAMERA_NAMES=(
    'FL CG ARRIVAL PERIM','FL CG ARRIVAL NOSE','FL CG ARRIVAL GATE',
    'FL CG ARRIVAL STBD','FL CG ARRIVAL ISR','FL CG ARRIVAL MAST',
    'FL CG ARRIVAL CONVERT','FL CG ARRIVAL BELLY','FL CG ARRIVAL GEAR',
    'FL CG ARRIVAL LZ','FL CG ARRIVAL FLARE','FL CG ARRIVAL TOUCHDOWN',
    'FL CG ARRIVAL RAMP','FL CG ARRIVAL DEPLOY','FL CG ARRIVAL LIFTOFF',
    'FL CG ARRIVAL CLIMB','FL CG ARRIVAL DEPART',
)
MARKER=r'Aegis Reach\Supply Crate.fpe'
CHAIN_SCRIPT=r'aegis_reach\firstlight_cineguru_chain.lua'
CONTROLLER='FIRST LIGHT // CINEGURU NATIVE CHAIN'


def _suffix_key(entity,suffix):
    for key in entity:
        if key.split(':',1)[-1]==suffix:return key
    return None


def _get(entity,suffix,default=0):
    key=_suffix_key(entity,suffix)
    return entity.get(key,default) if key else default


def _add_controller(build):
    build.add(MARKER,CONTROLLER,260,-9500,y=100,
              kind='controller',script=CHAIN_SCRIPT,
              **{'eleprof.physics':0,'eleprof.phyalways':1})


def apply(build):
    # Check both authoring metadata and serialized entity names: neither a partial
    # graph nor a fully resurrected graph is valid in a native-opening build.
    survivors = {
        str(p.get('name', '')) for p in build.placements
        if str(p.get('name', '')).startswith('FL CG ARRIVAL ')
    }
    survivors.update(
        str(_get(e, 'eleprof.name_s', '')) for e in build.entities
        if str(_get(e, 'eleprof.name_s', '')).startswith('FL CG ARRIVAL ')
    )
    if survivors:
        raise RuntimeError('legacy CineGuru ARRIVAL camera survived hard replacement: '
                           + ', '.join(sorted(survivors)))

    _add_controller(build)
    return {
        'native_chain':False,'camera_count':0,'first_camera':None,'last_camera':None,
        'link_ids':[],
        'relationship_model':'retired; no ARRIVAL camera graph after native hard replacement',
        'controller':CONTROLLER,'script':CHAIN_SCRIPT,
        'compatibility_only':True,
    }
