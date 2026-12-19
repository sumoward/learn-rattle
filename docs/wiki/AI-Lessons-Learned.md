# AI lessons learned

1. The bootstrap is the barrier: 32 GiB RAM, 4-6 hours on 12 cores,
   before the first proof. Check hardware before promising verified code.
2. Contracts are design tools. Stating `ensures` bounds forced explicit
   input limits that also keep arithmetic inside u64.
3. Integer cents in the provable core; float yield pricing in Python.
   Rattle's default tactic does not know Float.
4. "Verified" still has a trusted base: front end, AnTT checker,
   x86/Linux model, the rattle executable itself.
5. No Python FFI. Subprocess with a text protocol, honest fallback,
   and never label a stand-in binary as the real thing.
6. Never weaken a contract, add axioms, or use unproved to get a pass.
