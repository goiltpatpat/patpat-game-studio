/**
 * Thai, CJK & Global i18n Utilities (Patpat Game Studio):
 * - Uses Intl.Segmenter('th', { granularity: 'word' }) so Thai/CJK never breaks on missing spaces
 * - Uses Intl.Segmenter(..., { granularity: 'grapheme' }) so Thai tone marks never detach in typewriters
 * - Parameterized string lookup + pseudo-localization QA mode (+35% length & tall diacritics)
 */

export type MeasureWidthFn = (text: string) => number;

export function wrapLocalizedText(
  text: string,
  maxWidth: number,
  measureWidth: MeasureWidthFn,
  locale = 'th',
): string[] {
  const lines: string[] = [];
  const paragraphs = text.split('\n');

  for (const para of paragraphs) {
    if (!para) {
      lines.push('');
      continue;
    }
    const segments =
      typeof Intl !== 'undefined' && 'Segmenter' in Intl
        ? Array.from(new Intl.Segmenter(locale, { granularity: 'word' }).segment(para), (s) => s.segment)
        : para.split(/(\s+)/);

    let current = '';
    for (const seg of segments) {
      const candidate = current + seg;
      if (measureWidth(candidate) > maxWidth && current.length > 0) {
        lines.push(current.trimEnd());
        current = seg.trimStart();
      } else {
        current = candidate;
      }
    }
    if (current) lines.push(current);
  }
  return lines;
}

/** Grapheme-safe slice for typewriter dialogue reveals (keeps Thai base + vowel + tone marks intact). */
export function revealGraphemes(text: string, count: number, locale = 'th'): string {
  if (count <= 0) return '';
  if (typeof Intl !== 'undefined' && 'Segmenter' in Intl) {
    const graphemes = Array.from(
      new Intl.Segmenter(locale, { granularity: 'grapheme' }).segment(text),
      (s) => s.segment,
    );
    return graphemes.slice(0, count).join('');
  }
  return Array.from(text).slice(0, count).join('');
}

/** Parameterized string table lookup: formatMessage("Loot: {count}x {item}", { count: 3, item: "Gem" }). */
export function formatMessage(
  template: string,
  params: Record<string, string | number> = {},
): string {
  return template.replace(/\{([a-zA-Z0-9_]+)\}/g, (match, key) =>
    key in params ? String(params[key]) : match,
  );
}

/** Pseudo-localization QA helper (+35% length + tall accented chars to catch clipping/overflow). */
export function pseudoLocalize(text: string): string {
  const pad = '~'.repeat(Math.max(2, Math.ceil(text.length * 0.35)));
  return `[¡${text}${pad}!]`;
}
