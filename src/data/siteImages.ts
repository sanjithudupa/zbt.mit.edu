import images from './siteImages.generated.json'
const thumbnails: Record<string, string> = images
export function imageThumbnail(source: string): string {
  return thumbnails[source] ?? source
}
export function hasImage(source: string): boolean {
  return Object.prototype.hasOwnProperty.call(thumbnails, source)
}
