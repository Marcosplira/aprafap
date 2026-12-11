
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
    const addMessage = (text, sender, link) => {
        const message = document.createElement("p");
        message.className = sender === "visitor"
            ? "max-w-[90%] self-end rounded-xl bg-green-800 p-3 text-sm text-white"
            : "max-w-[90%] self-start rounded-xl bg-green-100 p-3 text-sm text-green-950";
        message.textContent = text;

        if (link) {
            const anchor = document.createElement("a");
            anchor.href = link.href;
            anchor.textContent = link.label;
            anchor.className = "mt-2 block font-bold underline";
            message.appendChild(anchor);
        }

        assistantMessages.appendChild(message);
        assistantMessages.scrollTop = assistantMessages.scrollHeight;
    };

    const getAnswer = (question) => {
        const normalized = question
            .toLocaleLowerCase("pt-BR")
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "")
            .replace(/[^\w\s]/g, " ")
            .replace(/\s+/g, " ")
            .trim();

        if (/^(oi|ola|bom dia|boa tarde|boa noite|tudo bem|como vai)$/.test(normalized)) {
            return {
                text: "Olá! Tudo bem por aqui. Posso orientar você sobre publicações, documentos, projetos, cadastro e acesso pelo celular. O que gostaria de saber?",
                link: null,
            };
        }

        if (/obrigad|agradec|valeu/.test(normalized)) {
            return {
                text: "Por nada! Se precisar, posso ajudar a encontrar publicações, projetos ou o QR Code do site.",
                link: null,
            };
        }

        const asksToManage = /cadastr|editar|gerenciar|publicar|rascunho|painel/.test(normalized);
        const asksAboutProjects = /projeto|acao|atividade|evento/.test(normalized);
        const asksAboutPublications = /publicac|document|recurso|contas|financeir/.test(normalized);

        if (asksToManage && asksAboutProjects) {
            return {
                text: "A equipe autorizada pode cadastrar ou editar projetos, atividades e eventos na área de gestão. O acesso exige login.",
                link: {
                    href: assistant.dataset.projectAdminUrl,
                    label: "Abrir cadastro de projetos",
                },
            };
        }

        if (asksToManage && asksAboutPublications) {
            return {
                text: "A equipe autorizada pode cadastrar ou editar publicações e documentos na área de gestão. O acesso exige login.",
                link: {
                    href: assistant.dataset.publicationAdminUrl,
                    label: "Abrir cadastro de publicações",
                },
            };
        }

        if (asksToManage) {
            return {
                text: "A área de gestão reúne os cadastros de publicações e projetos. O acesso exige login de uma pessoa autorizada pela associação.",
                link: {
                    href: assistant.dataset.managementUrl,
                    label: "Abrir área de gestão",
                },
            };
        }

        if (/qr|celular|camera|codigo/.test(normalized)) {
            return {
                text: "Na página inicial, use a câmera do celular para ler o QR Code e abrir o endereço público do site.",
                link: {
                    href: assistant.dataset.qrUrl,
                    label: "Ver QR Code",
                },
            };
        }

        if (asksAboutPublications || /transparen|filtro|buscar|consulta/.test(normalized)) {
            return {
                text: "Você pode pesquisar as publicações, filtrar por categoria e abrir os documentos disponíveis no Portal da Transparência.",
                link: {
                    href: assistant.dataset.transparencyUrl,
                    label: "Ir direto às publicações",
                },
            };
        }

        if (asksAboutProjects) {
            return {
                text: "Os projetos, atividades e eventos publicados pela associação ficam na página inicial.",
                link: {
                    href: assistant.dataset.projectsUrl,
                    label: "Ir direto a projetos e ações",
                },
            };
        }

        if (/quem|aprafap|associac/.test(normalized)) {
            return {
                text: "A APRAFAP é a Associação dos Produtores Rurais e Agricultores Familiares de Picuí, na Paraíba.",
                link: {
                    href: assistant.dataset.aboutUrl,
                    label: "Conhecer a associação",
                },
            };
        }

        if (/inicio|comecar|pagina inicial/.test(normalized)) {
            return {
                text: "Você pode voltar ao início do site por este atalho.",
                link: {
                    href: assistant.dataset.homeUrl,
                    label: "Voltar ao início",
                },
            };
        }

        return {
            text: "Ainda não entendi essa dúvida. Posso ajudar com documentos e publicações, projetos e ações, cadastro da equipe, QR Code ou informações da APRAFAP. Tente uma pergunta rápida.",
            link: null,
        };
    };

    const sendQuestion = (question) => {
        const value = question.trim();
        if (!value) {
            return;
        }

        addMessage(value, "visitor");
        const answer = getAnswer(value);
        addMessage(answer.text, "assistant", answer.link);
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