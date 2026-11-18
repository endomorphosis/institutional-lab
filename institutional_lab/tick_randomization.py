"""Opt-in deterministic tick/stream substreams for integrated experiments.

Not an engine default and not person/event-level common random numbers.
"""
import hashlib
import json
from random import Random
from .integrated_society import IntegratedSocietyWorld


def tick_stream_seeds(seed,tick,streams,namespace):
    """Stable SHA-256 domain-separated seeds; do not use Python's salted hash."""
    if type(seed) is not int or type(tick) is not int or tick<1:
        raise ValueError('Require integer run seed and positive integer tick')
    if not isinstance(namespace,str) or not namespace.strip():
        raise ValueError('Require an explicit nonempty experiment namespace')
    names=tuple(streams)
    if not names or any(not isinstance(s,str) or not s for s in names) or len(set(names))!=len(names):
        raise ValueError('Require distinct nonempty stream names')
    return {name:hashlib.sha256(json.dumps(
        ['institutional-lab/tick-stream/v1',namespace,seed,tick,name],
        separators=(',',':'),ensure_ascii=True).encode()).hexdigest() for name in sorted(names)}


def prepare_tick(world,*,namespace):
    """Reset each independently owned Random stream once before the next tick.

    Validation precedes mutations. Initialization draws are never reset. A failed
    world step must not be retried through this protocol as if it had succeeded.
    """
    if not isinstance(world,IntegratedSocietyWorld):raise ValueError('Integrated world required')
    if world._integrated_in_step or not world._observation_step_complete:
        raise ValueError('Require a successfully completed tick boundary')
    tick=world.tick+1
    if getattr(world,'_keyed_randomization_prepared_tick',None)==tick:
        raise ValueError('This next tick has already been prepared')
    streams={name:rng for name,rng in vars(world).items() if isinstance(rng,Random)}
    if len({id(rng) for rng in streams.values()})!=len(streams):
        raise ValueError('Each named RNG stream must be independently owned')
    seeds=tick_stream_seeds(world.seed,tick,streams,namespace)
    expected=getattr(world,'_keyed_randomization_streams',None)
    if expected is not None and expected!=tuple(seeds):
        raise ValueError('RNG stream inventory changed during keyed experiment')
    for name,digest in seeds.items():streams[name].seed(int(digest,16))
    world._keyed_randomization_prepared_tick=tick
    world._keyed_randomization_streams=tuple(seeds)
    return {'tick':tick,'namespace':namespace,'stream_seed_sha256':seeds}
