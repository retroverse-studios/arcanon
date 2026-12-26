import picked from '../../art/picked.json';

/** The painted packs that are finished: all 78 cards and a back. */
export const FINISHED = new Set(Object.entries(picked).filter(([, cards]) => Object.keys(cards).length === 79).map(([pack]) => pack));
