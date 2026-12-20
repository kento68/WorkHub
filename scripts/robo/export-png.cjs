// SVGの表示結果をPNGへ書き出す開発用処理。Web表示ではNode.jsや外部ライブラリは不要。
const fs = require('node:fs');
const path = require('node:path');
const {createRequire} = require('node:module');
const renderer = process.env.ROBO_RENDERER_ROOT
	? createRequire(path.resolve(process.env.ROBO_RENDERER_ROOT, 'package.json'))('@resvg/resvg-js')
	: require('@resvg/resvg-js');
// 共通素材ZIPは従来の配置を保ち、WorkHub内では公開素材の原本を直接参照する。
const standaloneRoot = path.resolve(__dirname, '..');
const root = fs.existsSync(path.join(standaloneRoot, 'assets/manifest.json'))
	? standaloneRoot
	: path.resolve(standaloneRoot, '../src/main/webapp/kakuichi-robo');
// 元画像全体を各素材へ重複埋め込みしないため、SVGのロゴ表示範囲を原寸で一度書き出す。
const logo = fs.readFileSync(path.join(root, 'assets/svg/logo-from-adopted.svg'));
fs.writeFileSync(path.join(root, 'assets/png/logo-from-adopted.png'), new renderer.Resvg(logo, {font:{loadSystemFonts:false}}).render().asPng());
if (process.argv.includes('--logo-only')) process.exit(0);
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'assets/manifest.json'), 'utf8'));
for (const item of manifest.variants) {
	const svg = fs.readFileSync(path.join(root, 'assets/svg', item.file + '.svg'));
	for (const size of [256, 1024]) {
		const result = new renderer.Resvg(svg, {fitTo: {mode: 'width', value: size}, font: {loadSystemFonts: false}});
		const target = path.join(root, 'assets/png', `${item.file}-${size}.png`);
		fs.writeFileSync(target, result.render().asPng());
	}
}
console.log(`${manifest.variants.length * 2}個の透明背景PNGを書き出しました。`);
