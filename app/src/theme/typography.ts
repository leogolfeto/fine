// Tipografia do design system com Nunito no lugar da Circularxx.
// Pesos de título limitados a 500; display reduzido para telas pequenas.
export const fontFamily = {
  regular: 'Nunito_400Regular',
  medium: 'Nunito_500Medium',
  bold: 'Nunito_700Bold',
} as const;

export const typography = {
  headingLg: { fontFamily: fontFamily.medium, fontSize: 38, lineHeight: 41.8, letterSpacing: -1.5 },
  headingSm: { fontFamily: fontFamily.regular, fontSize: 24, lineHeight: 31.2 },
  bodyMd: { fontFamily: fontFamily.regular, fontSize: 16, lineHeight: 24 },
  caption: { fontFamily: fontFamily.regular, fontSize: 12, lineHeight: 18 },
  eyebrow: { fontFamily: fontFamily.medium, fontSize: 12, lineHeight: 20.8 },
} as const;
