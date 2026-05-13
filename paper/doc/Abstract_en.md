# Design and Implementation of Cross-modal Flood Inundation Area Change Detection System Based on BIT

# Abstract

Flood disaster is one of the most frequent natural disasters in the world. It is of great significance to quickly and accurately obtain the flood inundation range for disaster prevention and mitigation. The spectral information of optical remote sensing image is rich, but it is easily affected by cloud and rain weather. Synthetic aperture radar has all-weather imaging capabilities. However, its inherent speckle noise and geometric distortion cannot be ignored. Single-mode data is difficult to fully meet the needs of flood inundation range change detection. In this paper, four change detection networks, BIT, FC-EF, DSIFN and HAFF, are selected for the optical-SAR cross-modal flood inundation range change detection scenario, and a unified comparative training and evaluation are carried out on the CAU-FLOOD cross-modal flood change detection dataset. The experimental results show that the BIT model performs best in all indicators, so it is used as the main reasoning engine of the system. On this basis, this paper designs and implements a four-tier architecture cross-modal flood inundation range change detection system with front-end and back-end separation, aiming at facilitating non-professional users to complete cross-modal flood inundation range change detection through the Web interface. The system includes two independent applications : the user side and the management side. It supports core functions such as single detection, batch detection, and review marking, and realizes real-time push of task status through WebSocket. Verified by functional and non-functional tests, the system meets the design requirements in terms of functional integrity, reasoning performance and security.

# Keywords
# Flood extraction 
# Change detection
# Cross-modal
# BIT
