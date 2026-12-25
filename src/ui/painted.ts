import picked from '../../art/picked.json';

/** The linocuts that are finished. Until the rest are, the cartridge's picture stands in. */
export const PAINTED = new Set(Object.keys(picked).filter((k) => k !== 'back').map(Number));
