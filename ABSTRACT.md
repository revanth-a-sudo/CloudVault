# Abstract

**Project Title:** CloudVault: A Secure and Deduplicated Cloud Storage System with Enhanced UX

**Abstract:**

In an era of increasing data generation, the demand for secure, efficient, and user-friendly cloud storage solutions is paramount. This project presents **CloudVault**, a robust web-based application designed to provide secure file backup and recovery services while optimizing storage efficiency and delivering a premium user experience. Built using the Flask framework and MySQL, CloudVault addresses the critical challenges of data security and storage redundancy through the implementation of AES encryption and file-level deduplication.

The core functionality of CloudVault revolves around its secure backbone. Upon upload, files are uniquely identified using cryptographic hashing. This hash serves a dual purpose: it enables the system to detect and prevent duplicate data storage (deduplication), significantly reducing storage overhead, and it acts as an index for determining physical storage paths. Non-duplicate files are encrypted before being written to the disk, ensuring that user data remains protected at rest.

Beyond backend efficiency, CloudVault places a strong emphasis on User-Centric Design. The frontend interface utilizes modern "Glassmorphism" aesthetics, animated gradients, and responsive layouts to ensure accessibility and visual engagement across devices. Users are provided with a comprehensive dashboard that offers real-time statistics on storage usage, a history of file activities, and intuitive controls for uploading, downloading, and managing files.

Furthermore, the system integrates utility features such as on-the-fly file format conversion during download, enhancing interoperability. By combining strong security protocols, storage optimization algorithms, and a polished, modern interface, CloudVault offers a compelling solution for personal secure cloud storage needs.

**Keywords:** Cloud Storage, Data Deduplication, Encryption, Flask, MySQL, Web Development, User Experience (UX), AES.
