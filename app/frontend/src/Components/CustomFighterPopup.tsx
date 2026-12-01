import Button from 'react-bootstrap/Button';
import Modal from 'react-bootstrap/Modal';
import {useState} from 'react';


interface onHideProps{
    onHide: () => void
    show: boolean

}

function CustomFighterPopup({onHide: disabled} : onHideProps, show : onHideProps) {
   
        return(
            // <Modal show={show} onHide={onHide}>
            //     <Modal.Dialog>
            //         <Modal.Title>
            //             MODAL TEST
            //         </Modal.Title>
            //     </Modal.Dialog>
            // </Modal>
            <></>
        );
}
export default CustomFighterPopup