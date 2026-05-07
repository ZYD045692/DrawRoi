# Flood Change Detection System Based on BIT

## Abstract

Flood disasters are among the most frequent and devastating natural hazards worldwide. Rapid and accurate extraction of flood inundation extent is essential for disaster mitigation and response. This thesis addresses the problem of optical-SAR cross-modal flood change detection by applying four existing change detection models — BIT, FC-EF, DSIFN, and HAFF — to the CAU-FLOOD flood dataset under unified training conditions. The BIT model, which achieved the best overall performance, was selected as the inference engine. Based on this, a full-stack flood change detection system was designed and implemented with separate user-facing and administrator-facing frontend interfaces. The system adopts a three-tier architecture: the user and admin frontends are built with Vue 3, the backend is based on Spring Boot WebFlux, and the model inference service is independently deployed using PyTorch and Flask, with communication via REST API and WebSocket. Core functionality includes single-image detection, batch detection, task history queries, user management, review annotation, and bilingual (Chinese/English) support. The system has been validated through functional and performance testing.

Keywords  flood detection  change detection  SAR  cross-modal  BIT
