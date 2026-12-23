// Configuração do site do StarlingNative (Starlight).
// O conteúdo de src/content/docs/<seção>/ é montado pelo sincronizar.py a partir de ../docs/:
// não edite essas pastas à mão (só index.mdx, a capa, é daqui).
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import starlightLinksValidator from 'starlight-links-validator';

// Uma entrada por seção; a ordem das páginas vem da numeração dos arquivos em docs/.
const secao = (label, directory) => ({ label, items: [{ autogenerate: { directory } }] });

export default defineConfig({
	site: 'https://kojitojacobe.github.io',
	base: '/starling-devtools',
	// Páginas que mudaram de nome depois da 2.0.0: o endereço antigo continua abrindo.
	redirects: {
		'/conteudo/interface': '/starling-devtools/conteudo/hud/',
		'/conteudo/telas': '/starling-devtools/conteudo/overlays/',
		'/propriedades/telas-e-interface': '/starling-devtools/propriedades/overlays-e-hud/',
		'/referencia/interface': '/starling-devtools/referencia/hud/',
	},
	integrations: [
		starlight({
			title: 'StarlingNative',
			description: 'Crie mods para o Starling com TOML e Lua, sem escrever Rust.',
			logo: { src: './src/assets/logo.svg' },
			defaultLocale: 'root',
			locales: { root: { label: 'Português', lang: 'pt-BR' } },
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/kojitojacobe/starling-devtools' },
			],
			customCss: [
				'@fontsource/geist-sans/400.css',
				'@fontsource/geist-sans/600.css',
				'@fontsource/geist-mono/400.css',
				'@fontsource/pixelify-sans/600.css',
				'./src/styles/starling.css',
			],
			// Quebra a linha em vez de cortar: nos TOMLs, a explicação fica no comentário do fim da linha.
			expressiveCode: { defaultProps: { overridesByLang: { 'toml,sh,powershell': { wrap: true } } } },
			components: { Footer: './src/components/Rodape.astro' },
			plugins: [starlightLinksValidator()],
			sidebar: [
				secao('Introdução', 'introducao'),
				secao('Tutoriais', 'tutoriais'),
				secao('Conteúdo (TOML)', 'conteudo'),
				secao('Propriedades do TOML', 'propriedades'),
				secao('Scripts Lua', 'scripts'),
				secao('Avançado', 'avancado'),
				secao('Extensões de editor', 'editores'),
				secao('Referência', 'referencia'),
				secao('Exemplos', 'exemplos'),
				secao('Por dentro do compilador', 'por-dentro'),
			],
		}),
	],
});
