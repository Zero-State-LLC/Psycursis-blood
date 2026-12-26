# Seat Fabric and lightweight native in-guest agent

We generalize browser fleets into a hypervisor-agnostic `SeatFabric` model with provider descriptors (`in_memory`, `docker_headed`, `microvm`, `noca`, `remote_mesh`) and a native `--guest-agent` HTTP mode serving `/guest/delta` and `/guest/act`. Running semantic deltas, foveated planning, and containment locally inside each headed Seat keeps the native binary's tiny footprint as an advantage at multi-Seat scale.

## Consequences

- Pure `caps: []` state machines in `pkg/psy_domain/seat_fabric.blood` verify CoW snapshot/fork/collapse invariants with zero I/O.
- Guest HTTP endpoints reuse the existing `std.sys.Poll`-backed keep-alive server with Bearer-only auth.
