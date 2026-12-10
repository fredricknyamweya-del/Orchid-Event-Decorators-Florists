import { useEffect } from "react";

const activeLocks = new Set();
let previousOverflow = "";

export function useScrollLock(isLocked) {
  useEffect(() => {
    if (!isLocked) return undefined;

    const body = document.body;
    if (!body) return undefined;

    const lockId = Symbol("scroll-lock");
    if (activeLocks.size === 0) {
      previousOverflow = body.style.overflow;
      body.style.overflow = "hidden";
    }
    activeLocks.add(lockId);

    return () => {
      activeLocks.delete(lockId);
      if (activeLocks.size === 0) {
        body.style.overflow = previousOverflow;
      }
    };
  }, [isLocked]);
}