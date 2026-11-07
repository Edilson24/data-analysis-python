import customtkinter as ctk


class SecurityView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=14, pady=14)

        self._section(
            scroll,
            "Cenário didático: indisponibilidade do WMS",
            "Durante a expedição, a equipa deteta que o WMS está indisponível e os "
            "terminais de armazém não conseguem consultar pedidos. A aplicação "
            "apresenta este caso apenas como exercício de continuidade operacional; "
            "não executa ataques nem altera sistemas.",
        )
        self._section(
            scroll,
            "Impacto nos pilares CID",
            "Confidencialidade — limitar o acesso aos dados de clientes e pedidos e "
            "verificar possível exposição. Integridade — reconciliar pedidos, stock "
            "e movimentos antes de retomar. Disponibilidade — ativar procedimentos "
            "manuais aprovados e recuperar o WMS a partir de cópias de segurança "
            "verificadas.",
        )
        self._section(
            scroll,
            "Protocolo de resposta",
            "1. Comunicar o incidente ao responsável de TI e às operações. "
            "2. Isolar apenas equipamentos confirmados como afetados, preservando "
            "registos para investigação. 3. Priorizar pedidos críticos com processo "
            "manual controlado e registo de auditoria. 4. Validar cópias de segurança "
            "e integridade dos dados antes da reposição. "
            "5. Reconciliar operações e notificar as partes relevantes.",
        )
        self._section(
            scroll,
            "Tecnologia e tratamento etico",
            "GPS ajuda a estimar atrasos e reencaminhar entregas; RFID apoia a "
            "localização de artigos; sensores IoT alertam para desvios de temperatura. "
            "Recolher apenas dados necessários, restringir acessos, definir prazos "
            "de retenção e explicar aos trabalhadores a finalidade da monitorização.",
        )

    @staticmethod
    def _section(parent, title: str, text: str):
        card = ctk.CTkFrame(parent, corner_radius=14)
        card.pack(fill="x", padx=8, pady=8)
        ctk.CTkLabel(
            card,
            text=title,
            anchor="w",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(fill="x", padx=18, pady=(16, 8))
        ctk.CTkLabel(
            card,
            text=text,
            anchor="w",
            justify="left",
            wraplength=980,
        ).pack(fill="x", padx=18, pady=(0, 16))
