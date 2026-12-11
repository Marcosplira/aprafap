
const menuButton = document.getElementById("menu-button");
const mobileMenu = document.getElementById("mobile-menu");

if (menuButton && mobileMenu) {
    menuButton.addEventListener("click", () => {
        const isHidden = mobileMenu.classList.toggle("hidden");

        menuButton.setAttribute("aria-expanded", String(!isHidden));
    });

    document.querySelectorAll("#mobile-menu a").forEach(link => {
        link.addEventListener("click", () => {
            mobileMenu.classList.add("hidden");
            menuButton.setAttribute("aria-expanded", "false");
        });
    });
}

const year = document.getElementById("ano");
if (year) {
    year.textContent = new Date().getFullYear();
}

const assistant = document.getElementById("assistente-digital");
const assistantOpen = document.getElementById("assistente-abrir");
const assistantClose = document.getElementById("assistente-fechar");
const assistantForm = document.getElementById("assistente-form");
const assistantInput = document.getElementById("assistente-pergunta");
const assistantMessages = document.getElementById("assistente-mensagens");

if (
    assistant &&
    assistantOpen &&
    assistantClose &&
    assistantForm &&
    assistantInput &&
    assistantMessages
) {
    const managerSummary = assistant.dataset.managerSummary.trim();
    const managerRecommendation = assistant.dataset.managerRecommendation.trim();
    const welcomeMessage = assistantMessages.querySelector("[data-assistant-welcome]");
    if (welcomeMessage) {
        const hour = new Date().getHours();
        const greeting = hour < 12 ? "Bom dia" : hour < 18 ? "Boa tarde" : "Boa noite";
        welcomeMessage.textContent =
            managerSummary
                ? `${greeting}! Posso resumir os cadastros, ajudar com publicações e abrir os atalhos da gestão.`
                : `${greeting}! Posso ajudar você a encontrar publicações, projetos e informações sobre o portal.`;
    }

    let waitingForSignupChoice = false;

    const addMessage = (text, sender, link, actions = []) => {
        const message = document.createElement("div");
        message.className = sender === "visitor"
            ? "max-w-[90%] self-end rounded-xl bg-green-800 p-3 text-sm text-white"
            : "max-w-[90%] self-start rounded-xl bg-green-100 p-3 text-sm text-green-950";
        const paragraph = document.createElement("p");
        paragraph.className = "whitespace-pre-line";
        paragraph.textContent = text;
        message.appendChild(paragraph);

        if (link) {
            const anchor = document.createElement("a");
            anchor.href = link.href;
            anchor.textContent = link.label;
            anchor.className = "mt-2 block font-bold underline";
            message.appendChild(anchor);
        }

        if (actions.length) {
            const actionList = document.createElement("div");
            actionList.className = "mt-3 flex flex-wrap gap-2";
            actions.forEach((action) => {
                const anchor = document.createElement("a");
                anchor.href = action.href;
                anchor.textContent = action.label;
                anchor.className = "rounded-lg border border-green-700 bg-white px-3 py-2 text-xs font-bold text-green-900 hover:bg-green-50";
                actionList.appendChild(anchor);
            });
            message.appendChild(actionList);
        }

        assistantMessages.appendChild(message);
        assistantMessages.scrollTop = assistantMessages.scrollHeight;
    };

    const getAnswer = (question) => {
        let normalized = question
            .toLocaleLowerCase("pt-BR")
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "")
            .replace(/[^\w\s]/g, " ")
            .replace(/\s+/g, " ")
            .trim();

        const greetingMatch = normalized.match(/^(bom dia|boa tarde|boa noite|oi|ola|tudo bem|como vai)(?:\s|$)/);
        const greeting = greetingMatch
            ? greetingMatch[1].replace(/^\w/, (letter) => letter.toLocaleUpperCase("pt-BR"))
            : "";
        if (greetingMatch) {
            normalized = normalized.slice(greetingMatch[0].length).trim();
            normalized = normalized.replace(/^(tudo bem|como vai)\s*/, "").trim();
            if (!normalized) {
                waitingForSignupChoice = true;
                return {
                    text: `${greeting}! Seja bem-vindo(a) ao portal da APRAFAP. Precisa de ajuda para cadastrar uma publicação ou um projeto/ação?`,
                    link: null,
                    actions: [],
                };
            }
        }

        const respond = (text, link = null, actions = []) => ({
            text: greeting ? `${greeting}! ${text}` : text,
            link,
            actions,
        });

        if (/obrigad|agradec|valeu/.test(normalized)) {
            return respond("Por nada! Se precisar, posso ajudar a encontrar publicações, projetos ou o QR Code do site.");
        }

        const asksToManage = /cadastr|editar|gerenciar|publicar|rascunho|painel/.test(normalized);
        const asksAboutProjects = /projeto|acao|atividade|evento/.test(normalized);
        const asksAboutPublications = /publicac|document|recurso|contas|financeir/.test(normalized);
        const asksAboutSummary = /resum|indicador|grafic|dashboard/.test(normalized);
        const asksForRecommendation = /proximo passo|sugest|recomend|orientac|como melhorar|o que devo fazer/.test(normalized);

        if (asksAboutSummary || asksForRecommendation) {
            if (managerSummary) {
                const details = [
                    `Resumo dos cadastros:\n${managerSummary}`,
                    managerRecommendation
                        ? `Próximo passo recomendado:\n${managerRecommendation}`
                        : "",
                ].filter(Boolean).join("\n\n");
                return respond(
                    details,
                    null,
                    [
                        {
                            href: assistant.dataset.publicationAdminUrl,
                            label: "Nova publicação",
                        },
                        {
                            href: assistant.dataset.projectAdminUrl,
                            label: "Novo projeto ou ação",
                        },
                    ],
                );
            }
            return respond(
                "O resumo detalhado dos cadastros fica na área de gestão e exige uma conta autorizada.",
                {
                    href: assistant.dataset.managementUrl,
                    label: "Acessar área da equipe",
                },
            );
        }

        if (waitingForSignupChoice && /^(sim|preciso|precisa|quero|pode|claro|ajuda)\b/.test(normalized)) {
            waitingForSignupChoice = false;
            if (asksAboutProjects) {
                return respond(
                    "Claro! A equipe autorizada pode cadastrar projetos e ações. O acesso exige login.",
                    {
                        href: assistant.dataset.projectAdminUrl,
                        label: "Cadastrar projeto ou ação",
                    },
                );
            }
            if (asksAboutPublications) {
                return respond(
                    "Claro! A equipe autorizada pode cadastrar publicações e documentos. O acesso exige login.",
                    {
                        href: assistant.dataset.publicationAdminUrl,
                        label: "Cadastrar publicação",
                    },
                );
            }
            return respond(
                "O que deseja cadastrar? Escolha uma opção:",
                null,
                [
                    {
                        href: assistant.dataset.publicationAdminUrl,
                        label: "Publicação",
                    },
                    {
                        href: assistant.dataset.projectAdminUrl,
                        label: "Projeto ou ação",
                    },
                ],
            );
        }

        if (waitingForSignupChoice && /^(nao|obrigado|obrigada)\b/.test(normalized)) {
            waitingForSignupChoice = false;
            return respond("Tudo bem! Estou por aqui se precisar de ajuda.");
        }

        waitingForSignupChoice = false;

        if (asksToManage && asksAboutProjects) {
            return respond(
                "A equipe autorizada pode cadastrar ou editar projetos, atividades e eventos na área de gestão. O acesso exige login.",
                {
                    href: assistant.dataset.projectAdminUrl,
                    label: "Abrir cadastro de projetos",
                },
            );
        }

        if (asksToManage && asksAboutPublications) {
            return respond(
                "A equipe autorizada pode cadastrar ou editar publicações e documentos na área de gestão. O acesso exige login.",
                {
                    href: assistant.dataset.publicationAdminUrl,
                    label: "Abrir cadastro de publicações",
                },
            );
        }

        if (asksToManage) {
            return respond(
                "A área de gestão reúne os cadastros de publicações e projetos. O acesso exige login de uma pessoa autorizada pela associação.",
                {
                    href: assistant.dataset.managementUrl,
                    label: "Abrir área de gestão",
                },
            );
        }

        if (/qr|celular|camera|codigo/.test(normalized)) {
            return respond(
                "Use a câmera do celular para ler o QR Code e abrir o endereço público do site.",
                {
                    href: assistant.dataset.qrUrl,
                    label: "Ver QR Code",
                },
            );
        }

        if (asksAboutPublications || /transparen|filtro|buscar|consulta/.test(normalized)) {
            return respond(
                "Você pode pesquisar as publicações, filtrar por categoria e abrir os documentos disponíveis no Portal da Transparência.",
                {
                    href: assistant.dataset.transparencyUrl,
                    label: "Ir direto às publicações",
                },
            );
        }

        if (asksAboutProjects) {
            return respond(
                "Os projetos, atividades e eventos publicados pela associação ficam na página inicial.",
                {
                    href: assistant.dataset.projectsUrl,
                    label: "Ir direto a projetos e ações",
                },
            );
        }

        if (/quem|aprafap|associac/.test(normalized)) {
            return respond(
                "A APRAFAP é a Associação dos Produtores Rurais e Agricultores Familiares de Picuí, na Paraíba.",
                {
                    href: assistant.dataset.aboutUrl,
                    label: "Conhecer a associação",
                },
            );
        }

        if (/inicio|comecar|pagina inicial/.test(normalized)) {
            return respond(
                "Você pode voltar ao início do site por este atalho.",
                {
                    href: assistant.dataset.homeUrl,
                    label: "Voltar ao início",
                },
            );
        }

        return respond("Ainda não entendi essa dúvida. Posso ajudar com documentos e publicações, projetos e ações, cadastro da equipe, QR Code ou informações da APRAFAP. Tente uma pergunta rápida.");
    };

    const sendQuestion = (question) => {
        const value = question.trim();
        if (!value) {
            return;
        }

        addMessage(value, "visitor");
        const answer = getAnswer(value);
        addMessage(answer.text, "assistant", answer.link, answer.actions);
        assistantInput.value = "";
    };

    assistantOpen.addEventListener("click", () => {
        assistant.classList.remove("hidden");
        assistantOpen.classList.add("hidden");
        assistantOpen.setAttribute("aria-expanded", "true");
        assistantInput.focus();
    });

    assistantClose.addEventListener("click", () => {
        assistant.classList.add("hidden");
        assistantOpen.classList.remove("hidden");
        assistantOpen.setAttribute("aria-expanded", "false");
        assistantOpen.focus();
    });

    assistantForm.addEventListener("submit", (event) => {
        event.preventDefault();
        sendQuestion(assistantInput.value);
    });

    assistant.querySelectorAll(".assistente-pergunta").forEach((button) => {
        button.addEventListener("click", () => sendQuestion(button.textContent));
    });
}